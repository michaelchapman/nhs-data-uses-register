import tempfile
import unittest
from pathlib import Path
from unittest import mock

from pipeline import build, overviews, summarise
from pipeline.extract import extract

from .fixtures import FIRST_EDITION, dataset_aliases, site_meta, workbook_bytes

REFERENCE = "DARS-NIC-1-AAAAA"


def build_with(entries: dict, out: Path, as_of: str | None = None) -> str:
    """The first agreement's page, built with `entries` as data/summaries.json."""
    with dataset_aliases(), tempfile.TemporaryDirectory() as directory:
        path = Path(directory) / "summaries.json"
        data = extract(workbook_bytes())
        agreement = next(a for a in data["agreements"] if a["base_reference"].upper() == REFERENCE)
        for entry in entries.values():
            entry.setdefault("hash", overviews.text_hash(agreement["latest"]))
        overviews.write(entries, path)
        with mock.patch.object(overviews, "PATH", path):
            build.build(data, {**site_meta(), **({"as_of": as_of} if as_of else {})}, FIRST_EDITION, out)
    return (out / "agreements" / REFERENCE.lower() / "index.html").read_text()


def entry(**extra) -> dict:
    return {"summary": "Leeds studies maternity care.", "model": "claude-haiku-5-5", "written": "2026-10-31", **extra}


class Overview(unittest.TestCase):
    def test_the_about_page_names_the_model(self):
        with tempfile.TemporaryDirectory() as directory:
            build_with({REFERENCE: entry(model="claude-sonnet-5-5")}, Path(directory))
            about = (Path(directory) / "about" / "index.html").read_text()
        self.assertIn('id="ai-overviews"', about)
        self.assertIn("Claude Sonnet 5.5 from Anthropic", about)

    def test_a_current_overview_is_shown_and_flagged_as_ai_generated(self):
        with tempfile.TemporaryDirectory() as directory:
            page = build_with({REFERENCE: entry()}, Path(directory))
        self.assertIn('<h2 id="overview">Overview</h2>', page)
        self.assertIn("AI-generated summary, not part of the register.", page)
        # The model is named on the About page, not on every agreement page.
        self.assertNotIn("Claude Haiku 5.5", page)
        self.assertIn("/about/#ai-overviews", page)
        self.assertIn("Leeds studies maternity care.", page)
        # It comes before the register's own text, and stays out of the
        # page's description, which search engines show without the flag.
        self.assertLess(page.index('id="overview"'), page.index('id="purpose"'))
        head = page[: page.index("</head>")]
        self.assertNotIn("Leeds studies", head)

    def test_the_objective_folds_under_an_overview(self):
        # Without an overview the objective starts open (tests/test_site.py);
        # with one, the overview answers what the agreement is for.
        with tempfile.TemporaryDirectory() as directory:
            page = build_with({REFERENCE: entry()}, Path(directory))
        purpose = page[page.index('id="purpose"'):page.index('id="datasets"')]
        self.assertIn("Objective for processing", purpose)
        self.assertNotIn("data-highlight open>", purpose)

    def test_an_expired_agreement_says_when_its_term_ended(self):
        # Overviews are rewritten only when the text changes, so one written
        # while an agreement ran can outlive its term.
        with tempfile.TemporaryDirectory() as directory:
            current = build_with({REFERENCE: entry()}, Path(directory) / "now")
            ended = build_with({REFERENCE: entry()}, Path(directory) / "later", as_of="2031-01-01")
        self.assertNotIn("read the summary as what it was for", current)
        self.assertIn("The agreement's latest version ended on 1 January 2030, so read the summary as what it was for", ended)

    def test_the_instructions_ask_for_wording_that_outlives_the_term(self):
        self.assertIn('never "is using"', summarise.INSTRUCTIONS)

    def test_an_overview_of_older_text_is_not_shown(self):
        with tempfile.TemporaryDirectory() as directory:
            page = build_with({REFERENCE: entry(hash="0" * 16)}, Path(directory))
        self.assertNotIn('id="overview"', page)

    def test_a_flagged_overview_is_held_back(self):
        with tempfile.TemporaryDirectory() as directory:
            page = build_with({REFERENCE: entry(flags=["long: 120 words"])}, Path(directory))
        self.assertNotIn('id="overview"', page)

    def test_no_overviews_file_means_no_overview(self):
        with tempfile.TemporaryDirectory() as directory:
            page = build_with({}, Path(directory))
        self.assertNotIn('id="overview"', page)

    def test_the_hash_follows_the_purpose_text_only(self):
        version = {"objective": "A", "activities": "B", "title": "T"}
        self.assertEqual(overviews.text_hash(version), overviews.text_hash({**version, "title": "Other"}))
        self.assertNotEqual(overviews.text_hash(version), overviews.text_hash({**version, "objective": "A2"}))


class Checks(unittest.TestCase):
    SOURCE = "Organisation: University of Leeds\nThe study uses Hospital Episode Statistics (HES)."

    def test_a_plain_overview_passes(self):
        self.assertEqual(summarise.check("University of Leeds uses HES data to study hospital stays.", self.SOURCE), [])

    def test_a_claim_about_releases_is_flagged(self):
        flags = summarise.check("University of Leeds has not yet been released any data.", self.SOURCE)
        self.assertIn("says whether data was released", flags)

    def test_a_name_the_text_never_uses_is_flagged(self):
        flags = summarise.check("University of Leeds uses HES data from Scotland.", self.SOURCE)
        self.assertIn("names not in the text: Scotland", flags)

    def test_spelled_out_acronyms_compounds_and_possessives_pass(self):
        source = "Organisation: NHS Leeds ICB\nSUS data from accident and emergency, as the NIHR asked."
        summary = "NHS Leeds Integrated Care Board's NIHR-funded team uses Secondary Uses Service A&E data."
        self.assertEqual(summarise.check(summary, source), [])

    def test_a_long_overview_is_flagged(self):
        flags = summarise.check("University of Leeds " + "studies care " * 50, self.SOURCE)
        self.assertTrue(any(f.startswith("long:") for f in flags))

    def test_the_request_carries_the_purpose_text_but_not_the_activities(self):
        agreement = {
            "base_reference": REFERENCE, "title": "T", "organisation": "O",
            "latest": {"objective": "Obj", "activities": "Act", "expected_output": "Out",
                       "expected_benefits": "Ben", "yielded_benefits": "", "datasets": [{"name": "HES"}]},
        }
        text = summarise.agreement_text(agreement)
        for part in ("Obj", "Out", "Ben", "Datasets: HES", "## Benefits reported so far\n\nNot stated"):
            self.assertIn(part, text)
        self.assertNotIn("Act", text)
        params = summarise.request_params(agreement, "claude-haiku-5-5")
        self.assertEqual(params["model"], "claude-haiku-5-5")
        self.assertEqual(params["system"], summarise.INSTRUCTIONS)


class Retense(unittest.TestCase):
    BEFORE = "University of Leeds is using HES data from 2010 to study hospital stays. It published 3 papers."

    def test_present_tense_overviews_need_rewording_once(self):
        self.assertTrue(summarise.needs_retense({"summary": self.BEFORE}))
        self.assertTrue(summarise.needs_retense({"summary": "Leeds uses HES data."}))
        self.assertFalse(summarise.needs_retense({"summary": "Leeds's agreement covers HES data."}))
        self.assertFalse(summarise.needs_retense({"summary": "Leeds's agreement covers Secondary Uses Service data."}))
        self.assertFalse(summarise.needs_retense({"summary": self.BEFORE, "retensed": {}}))

    def test_the_request_sends_only_the_overview(self):
        params = summarise.retense_params(self.BEFORE, "claude-sonnet-5-5")
        self.assertEqual(params["system"], summarise.RETENSE_INSTRUCTIONS)
        self.assertEqual(params["messages"], [{"role": "user", "content": self.BEFORE}])

    def test_a_faithful_rewording_passes(self):
        after = "University of Leeds's agreement covers HES data from 2010, to study hospital stays. It published 3 papers."
        self.assertEqual(summarise.retense_flags(self.BEFORE, after), [])

    def test_added_or_dropped_names_and_numbers_are_flagged(self):
        after = "University of Leeds's agreement covers HES and ONS data from 2011 for hospital stays."
        flags = summarise.retense_flags(self.BEFORE, after)
        self.assertIn("rewording added: 2011, ONS", flags)
        self.assertIn("rewording dropped: 2010, 3", flags)

    def test_a_name_moved_to_the_start_of_a_sentence_is_not_dropped(self):
        before = "Leeds studies prescribing. So far, ICBs have used its analyses."
        after = "Leeds's agreement covers prescribing. ICBs have used its analyses."
        self.assertEqual(summarise.drift(before, after), [])

    def test_wording_still_in_the_present_is_flagged(self):
        flags = summarise.retense_flags(self.BEFORE, self.BEFORE)
        self.assertIn("still in the present: is using", flags)

    def test_a_rewording_is_stored_only_over_the_overview_it_was_made_from(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "summaries.json"
            entries = {
                "A": {"hash": "h1", "summary": self.BEFORE, "model": "claude-sonnet-5-5", "written": "2026-10-31"},
                "B": {"hash": "h2", "summary": "B is using HES.", "model": "claude-sonnet-5-5", "written": "2026-10-31"},
                "C": {"hash": "h3", "summary": "C is using HES.", "model": "claude-sonnet-5-5", "written": "2026-10-31"},
            }
            overviews.write(entries, path)
            record = {"model": "claude-sonnet-5-5", "submitted": "2026-11-08T08:00:00+00:00",
                      "hashes": {"A": "h1", "B": "old", "C": "h3"},
                      "originals": {"A": self.BEFORE, "B": "B is using HES.", "C": "C is using HES."}}
            after = "University of Leeds's agreement covers HES data from 2010, to study hospital stays. It published 3 papers."
            with mock.patch.object(overviews, "PATH", path):
                summarise.store_retense(record, {"texts": {"A": after, "B": "B's agreement covers HES.",
                                                          "C": "C is using HES and ONS data."}})
            stored = overviews.load(path)
        self.assertEqual(stored["A"]["summary"], after)
        self.assertEqual(stored["A"]["hash"], "h1")
        self.assertEqual(stored["A"]["retensed"], {"model": "claude-sonnet-5-5", "written": "2026-11-08"})
        self.assertNotIn("flags", stored["A"])
        self.assertEqual(stored["B"]["summary"], "B is using HES.")
        # A flagged rewording waits beside the overview, which stays shown.
        self.assertEqual(stored["C"]["summary"], "C is using HES.")
        self.assertEqual(stored["C"]["retense_draft"], "C is using HES and ONS data.")
        self.assertNotIn("flags", stored["C"])
        self.assertTrue(stored["C"]["retense_flags"])


class RewordingModels(unittest.TestCase):
    def test_only_rewordings_that_are_shown_count(self):
        entries = {
            "A": {"model": "claude-sonnet-5-5", "retensed": {"model": "claude-haiku-5-5"}},
            "B": {"model": "claude-sonnet-5-5", "retensed": {"model": "claude-opus-5-5"}, "retense_draft": "x"},
            "C": {"model": "claude-sonnet-5-5"},
        }
        self.assertEqual(overviews.rewording_models(entries), ["Claude Haiku 5.5"])
