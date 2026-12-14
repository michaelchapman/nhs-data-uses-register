"""The word index behind the agreements search.

An agreement's subject is in its purpose text — the objective, activities,
expected outputs and benefits — which runs to a median of 21,000 characters.
That is far too much to put in the page, so it is indexed here instead: one
JSON file per first character of a word, mapping each word to the agreements
whose latest version uses it. The page fetches only the files a search needs.
See docs/plan.md, "Searching the purpose text".

The index matches words, not substrings: across this much text, "ai" as a
substring is in almost every agreement ("maintain", "detail"). How a search
term is matched against the words (whole word or start of a word) is decided
in assets/filter.js; this module decides what the words are.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

from . import sources
from .names import display_name
from .references import slugify

# The text a search looks through: what the agreements table already searched,
# plus the latest version's purpose text. Only the latest version, since that is
# what the agreement's page shows; a match in superseded text couldn't be seen.
PROSE_FIELDS = ("objective", "activities", "expected_output", "expected_benefits", "yielded_benefits")

APOSTROPHES = re.compile(r"['’]")
WORD = re.compile(r"[a-z0-9]+")
# An acronym's plural as the register writes it: capitals, then a lower-case s.
ACRONYM_PLURAL = re.compile(r"\b([A-Z][A-Z0-9]*[A-Z])s\b")
ACRONYM = re.compile(r"\b([A-Z][A-Z0-9]*[A-Z])\b")

# A word in more than this share of agreements is stored as a bitset, which is
# smaller than a list of that many agreement numbers.
DENSE = 1 / 12


def words(text: str) -> set[str]:
    """The distinct words in `text`, as the search box splits a query.

    Apostrophes are dropped rather than split on, so "King's" is "kings".
    filter.js splits a search term the same way.
    """
    return set(WORD.findall(APOSTROPHES.sub("", text).lower()))


def heading_text(agreement: dict) -> str:
    """What a list of agreements shows for each one: a match here is visible in the row."""
    return " ".join([agreement["title"], agreement["base_reference"], agreement["organisation"], *agreement["dataset_names"]])


def prose_text(agreement: dict) -> str:
    latest = agreement["latest"]
    return " ".join(latest.get(field) or "" for field in PROSE_FIELDS)


def agreement_text(agreement: dict) -> str:
    return heading_text(agreement) + " " + prose_text(agreement)


# Purpose text often lists what the data may not be used for ("The Data will
# not be used for: - Marketing, sales or insurance purposes"). A search for
# "insurance" should not read those as uses, so words found only in such a
# passage are indexed apart, and the search ranks and labels them.
NEGATION = re.compile(
    r"\b(?:not|never|cannot|cant|wont|nor)\b[^.\n]{0,40}?\b"
    r"(?:used|shared|sold|disclosed|provide|provided|passed|made available|accessed|transferred|processed)\b",
    re.IGNORECASE,
)


def negated_spans(text: str) -> list[tuple[int, int]]:
    """Character ranges of `text` that say what the data will not be used for.

    A negation whose line ends in a colon introduces a list, which runs to the
    next blank line; otherwise the span ends with the sentence.
    """
    spans = []
    for match in NEGATION.finditer(text):
        line_end = text.find("\n", match.end())
        line_end = len(text) if line_end == -1 else line_end
        rest = text[match.end():line_end]
        if rest.rstrip().endswith(":") and "." not in rest:
            blank = re.compile(r"\n\s*\n").search(text, line_end)
            end = blank.start() if blank else len(text)
        else:
            stop = re.compile(r"[.;](?:\s|$)|\n").search(text, match.end())
            end = stop.start() if stop else len(text)
        spans.append((match.start(), end))
    return spans


def negated_words(text: str) -> set[str]:
    """Words of `text` that appear only inside passages saying what the data
    will not be used for."""
    spans = negated_spans(text)
    if not spans:
        return set()
    inside, outside, last = [], [], 0
    for start, end in spans:
        if start < last:
            start = last
        outside.append(text[last:start])
        inside.append(text[start:end])
        last = max(last, end)
    outside.append(text[last:])
    return words(" ".join(inside)) - words(" ".join(outside))


def build_index(agreements: list[dict]) -> dict[str, dict[str, dict[str, str]]]:
    """`{first character: {"words", "heading", "negated": {word: postings}}}`
    for `agreements`, in list order.

    `words` is every agreement using the word anywhere searched. `heading` is
    those using it in what a row shows (title, reference, organisation,
    datasets), so the search can put them first. `negated` is those using it
    only in a passage saying what the data will not be used for, which the
    search puts last and labels.

    An agreement is numbered by its position in `agreements`, which is the
    order the agreements table is rendered in; each row carries its number.

    Short search terms match whole words, so "GP" would miss "GPs". Letting
    any short word also match itself plus "s" would have "ha" find "has", so
    only acronyms are matched in the plural, judged from how each agreement's
    own text writes the word: "GPs" also indexes as "gp", and "GP" in capitals
    also as "gps" (once any agreement writes "GPs"). Judged per agreement, not
    by spelling, because the register has both "MRIs" (scans) and "MRIS" (a
    service), which look the same once lower-cased.
    """
    texts = [APOSTROPHES.sub("", agreement_text(a)) for a in agreements]
    acronyms = {m.group(1).lower() for text in texts for m in ACRONYM_PLURAL.finditer(text)}

    postings: dict[str, list[int]] = {}
    heading: dict[str, list[int]] = {}
    negated: dict[str, list[int]] = {}
    for number, text in enumerate(texts):
        found = words(text)
        found |= {m.group(1).lower() for m in ACRONYM_PLURAL.finditer(text)}
        found |= {m.group(1).lower() + "s" for m in ACRONYM.finditer(text) if m.group(1).lower() in acronyms}
        for word in found:
            postings.setdefault(word, []).append(number)
        shown = words(APOSTROPHES.sub("", heading_text(agreements[number])))
        for word in shown:
            heading.setdefault(word, []).append(number)
        for word in negated_words(APOSTROPHES.sub("", prose_text(agreements[number]))) - shown:
            negated.setdefault(word, []).append(number)

    total = len(agreements)
    shards: dict[str, dict[str, dict[str, str]]] = {}
    for word in sorted(postings):
        shard = shards.setdefault(word[0], {"words": {}, "heading": {}, "negated": {}})
        shard["words"][word] = encode(postings[word], total)
        if word in heading:
            shard["heading"][word] = encode(heading[word], total)
        if word in negated:
            shard["negated"][word] = encode(negated[word], total)
    return shards


def encode(numbers: list[int], total: int) -> str:
    """Agreement numbers, ascending, as compact text.

    Sparse: the gaps between numbers in hexadecimal, comma-separated ("3,1,a"
    is 2, 3, 13). Dense: "x" and a bitset in hexadecimal, bit n for agreement n;
    "x" because it is not a hexadecimal digit, as a first gap of 11 ("b") is.
    """
    if len(numbers) > total * DENSE:
        bits = 0
        for number in numbers:
            bits |= 1 << number
        return "x" + format(bits, "x")
    gaps, previous = [], -1
    for number in numbers:
        gaps.append(format(number - previous, "x"))
        previous = number
    return ",".join(gaps)


def decode(postings: str) -> list[int]:
    """The inverse of `encode`, as filter.js reads it."""
    if postings.startswith("x"):
        bits = int(postings[1:], 16)
        return [n for n in range(bits.bit_length()) if bits >> n & 1]
    numbers, previous = [], -1
    for gap in postings.split(","):
        previous += int(gap, 16)
        numbers.append(previous)
    return numbers


def write_index(agreements: list[dict], directory: Path) -> int:
    """Write one file per first character into `directory`; returns the count.

    `directory` is named for the edition, so a browser holding one edition's
    files never uses them to search another.
    """
    directory.mkdir(parents=True, exist_ok=True)
    shards = build_index(agreements)
    for key, entries in shards.items():
        (directory / f"{key}.json").write_text(
            json.dumps({"agreements": len(agreements), **entries}, separators=(",", ":")),
            encoding="utf-8",
        )
    return len(shards)


# Everyday words for the datasets people most often ask about, so a search
# for "GP records" or "A&E" also leads to the dataset pages the register
# names in its own terms. Matched against each dataset's name; the terms are
# searched, not shown.
LAY_TERMS: list[tuple[re.Pattern, list[str]]] = [
    (re.compile(r"general practice extraction|^gpes ", re.I), ["GP records", "GP data", "general practice", "family doctor"]),
    (re.compile(r"medicines dispensed", re.I), ["prescriptions", "prescribing", "pharmacy", "medicines"]),
    (re.compile(r"hospital episode statistics admitted", re.I), ["hospital records", "hospital admissions", "inpatient"]),
    (re.compile(r"hospital episode statistics outpatients", re.I), ["hospital records", "outpatient appointments"]),
    (re.compile(r"hospital episode statistics critical care", re.I), ["hospital records", "intensive care"]),
    (re.compile(r"hospital episode statistics accident|^emergency care data set", re.I), ["A&E", "emergency department", "casualty", "hospital records"]),
    (re.compile(r"^civil registrations? of death", re.I), ["deaths", "death records", "death certificates"]),
    (re.compile(r"^civil registration - births", re.I), ["births", "birth records"]),
    (re.compile(r"^mental health (services|minimum|and learning)", re.I), ["mental health records"]),
    (re.compile(r"psychological therapies", re.I), ["talking therapies", "mental health records"]),
    (re.compile(r"cancer registration", re.I), ["cancer records", "cancer registry"]),
    (re.compile(r"maternity services", re.I), ["pregnancy", "maternity records", "births"]),
    (re.compile(r"^covid-19 vaccination status", re.I), ["vaccinations", "covid vaccine"]),
    (re.compile(r"^diagnostic imaging data set", re.I), ["scans", "x-rays", "MRI"]),
    (re.compile(r"^national diabetes audit", re.I), ["diabetes"]),
    (re.compile(r"^(personal demographic service|demographics)$", re.I), ["NHS number", "addresses", "contact details"]),
    (re.compile(r"^community services data set", re.I), ["community health services", "district nursing"]),
    (re.compile(r"^adult social care$", re.I), ["social care"]),
]


def lay_terms(name: str) -> list[str]:
    return [term for pattern, terms in LAY_TERMS if pattern.search(name) for term in terms]


def names(organisations: list[dict], datasets: list[dict], dataset_groups: list[dict]) -> dict:
    """The organisation and dataset names a search is also matched against.

    Each entry is `[name, slug, agreements, other names, controller of, last
    listed, everyday terms]`, busiest first. Other names are the spellings merged onto the page, so
    "Addenbrooke's Hospital" finds Cambridge University Hospitals. `agreements`
    counts those the organisation applied for; `controller of` those naming it
    only as a data controller, which is all some organisations have. `last
    listed` is, for a page no longer in the register, the last edition that
    named it ("January 2023"), and empty otherwise; such a page's agreements
    are not counted, and it comes last.
    """
    def entries(pages: list[dict], others, lay=lambda page: []) -> list[list]:
        rows = []
        for page in pages:
            name = display_name(page["name"])
            other = sorted({display_name(n) for n in others(page)} - {name}, key=str.lower)
            gone = page.get("archived")
            rows.append([
                name, page["slug"], 0 if gone else page["agreement_count"], other,
                0 if gone else len(page.get("controller_agreements") or []),
                sources.edition_label(gone["last_edition"]) if gone else "",
                lay(page),
            ])
        return sorted(rows, key=lambda row: (bool(row[5]), -row[2], -row[4], row[0].lower()))

    # By page address: a dataset page is titled with the register's current
    # spelling, which need not be the alias file's canonical.
    variants: dict[str, list[str]] = {}
    for group in dataset_groups:
        variants.setdefault(slugify(group["canonical"]), []).extend(group.get("variants", []))
    return {
        "organisations": entries(organisations, lambda o: o.get("known_as") or []),
        "datasets": entries(
            datasets,
            lambda d: [*variants.get(d["slug"], []), *d.get("known_as", [])],
            lambda d: lay_terms(display_name(d["name"])),
        ),
    }


def write_names(organisations: list[dict], datasets: list[dict], dataset_groups: list[dict], directory: Path) -> None:
    """Write `names.json` beside the word index. No word starts with "names"
    as a file name, since the word files are named by one character."""
    directory.mkdir(parents=True, exist_ok=True)
    (directory / "names.json").write_text(
        json.dumps(names(organisations, datasets, dataset_groups), separators=(",", ":"), ensure_ascii=False),
        encoding="utf-8",
    )
