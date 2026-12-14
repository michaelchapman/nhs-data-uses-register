# Plan: what is left to do

The single list of outstanding work. The earlier plans (the facts store, the
local edition archive, version diffs, release coverage and NHS organisation
changes) are finished or folded in here, and their reasoning is kept in the git
history. What still governs the site lives in three places: the
[README](../README.md), the monthly routine in
[manual-updates.md](manual-updates.md), and the name rules in
[organisation-names.md](organisation-names.md).

**What the site is for.** It takes the Data Uses Registers NHS England
publishes and reproducibly reformats them into pages that are easier to read,
search, link to and cite. It is a presentation of the register, not a new
dataset: there is no expectation that it publishes the reformatted data, so a
proposal to add a data download starts from that rule. See
[section 3](#3-considered-and-not-planned). The one exception is
information the register's own files don't hold: `papers/papers.csv`, the
papers linked to agreements, stays (Michael, 2026-11-07).

**Its name** is Health Data Uses Explorer, matching healthdatauses.uk. It was
NHS Data Access Explorer until November 2026; the NHS name implied an
affiliation the "Unofficial" banner denies.

Last reviewed 2026-11-07, after a critical review of the site and both
repositories. Each item has an issue. In rough order of value:

1. [Following changes](#following-changes): a feed of what changed and a
   feedback link (#28)
2. [Dataset pages](#1-dataset-pages) (#56, #57)
3. A glossary of the register's terms (#27)
4. [Waiting on people](#2-waiting-on-people) (#51, #55, #78)
5. [Considered and not planned](#3-considered-and-not-planned)

## Following changes

Nobody can follow an organisation or a dataset without coming back to check,
and the site keeps no analytics, so who uses it is unknown. An Atom
feed of each edition's changes, one per organisation and dataset, built at
build time like every other page, answers the first. A link inviting people
to say how they use the site answers the second without tracking anyone.

The feeds are built (`pipeline/feeds.py`, November 2026): `/changes/feed.xml`
with an entry per edition, and `feed.xml` on every organisation and dataset
page an agreement that changed names, with an entry per change. The feedback
link waits for a decision on where replies go.
[Built](#built) keeps the reasoning of finished work that still decides how
the site behaves.

## 1. Dataset pages

Merging renamed datasets and titling each page with the register's current
name were built in #54 (see [Built](#dataset-names)). Two parts of #25 need
hand-written data, and so a person to check it:

- **Related datasets** (#56): successors and versions that stay separate
  pages, such as MHMDS → MHLDDS → MHSDS and IAPT v1.5 → v2, in a
  `data/dataset-relations.json` shaped like the organisation relations file.
- **Descriptions** (#57): a sentence or two and a link to NHS England's page
  for each dataset, starting with the 20 most-named, which cover 79% of
  agreements.

Each dataset page already charts its files by month (see [Built](#release-views)).

## 2. Waiting on people

The decisions below are tracked in #51, the dataset names in #55, and the
ICB release registers in #78.

- **Organisation names.** Two possible renames need someone who knows the
  companies: LA-SER Europe to Certara UK, and 2020 Delivery to The Public
  Service Consultants. They are listed, with the other decisions, in
  [organisation-names.md](organisation-names.md#waiting-for-a-decision).
  `odscheck` also lists NHS-looking names with no ODS code on every run: NHS
  England's regional offices before they were merged, and Welsh and Scottish
  bodies ODS does not hold usefully (NHS Lothian, NHS Wales Informatics
  Service).
- **Questions for the DARS team.** Why the latest versions of the UCL (MR623)
  and University of Bristol (Learning Disabilities Mortality Review) agreements
  left the register in February 2023, when the other four agreements that lost
  versions then were NHS England's own. Whether any test record other than
  DARS-NIC-401994-D5Q7S reached a published workbook. And why the release
  sheet lists so few files before 2020 (1,727 across 2016–2018, and 28
  agreements receiving files in January 2019 against a median of 215 a month
  since 2020), which decides where the charts of files released start. And
  why three months since then are low: 93 agreements received files in
  February 2022, 87 in April 2022 and 101 in June 2024.
- **Dataset names** (#55). Whether "Maternity Services Data Set" (180
  agreements, no files recorded) and "Maternity Services Data Set (MSDS) v1.5"
  (31) are one dataset, and "Alcohol Dependence" and "Alcohol Dependency
  Dataset" likewise. Both pairs are in use in the same edition, so
  `datasetcheck` cannot decide them.
- **ICB release registers** (#78). 21 integrated care boards have no entry
  in `data/onward-registers.json` yet. Their sites refuse automated checks or
  were checked only lightly, so someone needs to look for each board's
  sub-licence release register by hand. Until then their pages show nothing.
- **The ODS licence.** The site credits ODS under the Open Government Licence
  v3.0. That could not be checked against ODS's own pages from the build
  environment, which digital.nhs.uk refuses. It is worth confirming once.

## 3. Considered and not planned

- **Filters on sensitivity, legal basis for provision and type of data** (#23).
  Deferred, not rejected: #23 built the two questions that mattered most,
  confidential data and patient opt-outs (`pipeline/privacy.py`). Legal basis
  records NHS England's power to release, and 1,887 of 1,950 agreements cite
  the Health and Social Care Act 2012 s261, so a filter on it separates almost
  nothing; its consent and s251 values would also sit beside the confidential
  data filter's, meaning something different. If it is added, group it by
  statute and tidy the dash and quote variants first.

- **CSV extracts of the register.** Published until 2026-09-27, then removed.
  They were one edition's three sheets as CSV, which the register's own
  workbook already provides, and carried none of what the site adds: merged
  names, successions, status or change history. Extending them (#26) meant a
  41 MB file of purpose text. The downloads page, kept at its address but out
  of the menu, points to the workbook and to the facts store.
- **A CSV of the site's own reading of the agreements.** Built on 2026-09-29
  and taken out the same day: one row per agreement with the merged
  organisation pages, sectors, status, confidential data bases and opt-outs
  the site works out, and no purpose text. It is a reformatted dataset, which
  the site does not set out to publish (see the top of this plan). It may be
  revisited; the code is in the git history (`pipeline/export.py`).
- **Change downloads.** `downloads/changes.csv`, one row per change across every
  edition held (edition, previous edition, reference, base reference,
  organisation, kind, the fields changed and the agreement's URL), and
  `downloads/changes.json`, the same with the old and new values, word edits
  and the source of each succession. No single workbook holds the change
  history, and it is computed at build time, so publishing it would be cheap.
  Not planned all the same: it is a reformatted dataset, which the site does
  not set out to publish (see the top of this plan). The changes pages show
  that history.
- **An amendment log for prose.** Proposed to show old and new text between
  editions. Unnecessary: the facts store keeps every edition's text, so the
  site shows prose redlines already.
- **Paging the changes pages.** December 2022 was 1,192 rows. As one
  register-wide edit it is one row and a collapsed list, and the largest page is
  now 370 KB.
- **Holding the facts store in memory** to shorten the build further. The
  build reads each agreement's file twice, once for the edition it shows and
  once for every edition's changes and timeline (`changes.every_edition`), in
  about 28 seconds. Reading one agreement at a time keeps peak memory near
  650 MB, which matters more.

## Built

### Checks that pages agree (November 2026)

The site now joins six layers: the register, its change history, NHS
Digital's earlier release registers, papers, sublicensing registers and AI
overviews. A review in November 2026 found them contradicting each other on
some pages, so CI now checks the built site as well as the code:
`pipeline/sitecheck.py` fails when a figure (an agreement's files or status,
the count in term, the agreements with papers) differs between pages,
`tests/browser/` tests the search in a browser, and `run --strict` fails on
any build warning. What the review fixed:

- **Overviews outlive terms.** An overview is rewritten only when the text
  changes, so one written while an agreement ran reads as if it still does.
  The instructions now ask for wording that stays true afterwards, and pages
  for ended agreements say when the term ended under the overview.
- **One "Since" date.** An agreement page's start date now matches the
  agreements list: the earlier of its first version's start and the first
  earlier release register listing data released under it.
- **Searches that a filter hides.** The agreements list opens on agreements
  in term, so a search for an expired one found nothing and suggested
  shorter words. It now says how many matches the filters hide, with a
  button to show them.

### Papers, earlier registers and sublicensing (November 2026)

Each is described in the README and on the About page, which say how it is
built and what it cannot show: papers linked to agreements from a separate
review (`data/outputs.json`, `pipeline/outputs.py`), NHS Digital's release
registers from 2015 to June 2021 (`pipeline/earlier.py`), and the projects
and papers sublicensing holders list (`data/onward-registers.json`,
`pipeline/onward.py`).

### AI overviews

Built in October 2026. An agreement page opens with two or three sentences on
who is using the data, what data it is and what for, written by an AI model
from the latest version's purpose text. Michael agreed to it on the condition
that it is clearly flagged as AI-generated and not part of the register, which
is what decides the rules below.

- **Labelled before anything else.** The section reads "AI-generated summary,
  not part of the register", points to the register's text as the
  authoritative version, and links to the About page's "AI-generated
  summaries" section, which names the model and says how overviews are
  written and checked. It stays out of the page's
  meta description, which a search engine would show without the label, and
  out of the agreements search.
- **Written on a maintainer's machine.** `python -m pipeline.summarise` sends
  the agreements to the Claude Batch API and stores the results in
  `data/summaries.json`. The key never goes into CI, and the build makes no
  API call.
- **Never stale.** Each overview records a hash of the text it was written
  from (`pipeline/overviews.py`). When NHS England edits the text, the hash no
  longer matches, and the page shows no overview until the next run.
- **True after the agreement ends.** The first overviews said "is using",
  which stops being true when an agreement ends, and an overview isn't
  rewritten then. The instructions now ask for wording that outlives the term.
  In November 2026 Michael chose to fix the existing ones cheaply:
  `summarise retense` sent only each overview to Haiku, asking it to change
  the tense and nothing else ($0.17 for 2,533, against about $5.80 to rewrite
  the ended agreements' overviews from the register text with Sonnet). A
  rewording that added or dropped a name or number, or still spoke in the
  present, was held back beside the overview it would replace, as
  `retense_draft`. Michael then asked for those to be fixed: the 110 held
  back and 3 that failed were reworded again by Sonnet ($0.15, with
  `retense --flagged`), and the 45 it was flagged on were read and accepted,
  4 with a small edit, so every reworded overview is shown. Pages for ended
  agreements also say, under the overview,
  that the term has passed.
- **Checked before it is shown.** An overview is held back, with its reasons
  in `flags`, if it runs past 90 words, says whether data was or was not
  released (the release views' wording rules apply), trips `clichecheck`, or
  names something the source text never uses. A person reads it and deletes
  the flags, or rewrites it.
- **What it is written from.** The objective, expected output, expected
  benefits and benefits reported so far. "Processing activities" is left out:
  it is mostly standard wording on storage and security, and over a quarter
  of the text. The first three fields are cut at 4,000 characters; reported
  benefits are sent in full, since updates are added at the end. Where the
  text reports a specific benefit that has already happened, the overview
  says so in one sentence.
- **Cost.** Measured on the October 2026 edition: 1,984 agreements. Sending
  every field was about 13 million input tokens: under $1 on Claude Haiku
  5.5 as a batch, about $15 on Claude Sonnet 5.5. With the fields above it
  is about 6.7 million, and Sonnet comes to about $7-8. Each edition changes
  the text of 30 to 120 agreements, so a month costs well under $1.
  `summarise estimate` gives the figure for whatever is outstanding.
- **Choosing the model.** `summarise pilot` writes 40 agreements' overviews
  from both models side by side, in `_summaries/pilot.md`, for a person to
  compare before a full run (`--model` picks just one). In the October 2026
  pilot Sonnet's overviews were tighter and plainer, so it is the default.

### Amendments, verifying workbooks, and folded headings

Built in October 2026.

- **Amendments on the changes page** (#48). The page now opens by saying what
  an in-place amendment is: an edit NHS England makes to an existing record
  without a new version number, with no official changelog. That is the site's
  own contribution. An agreement's "Amended this month" tag is followed, under
  the version's summary, by a link to the amendment in its register history.
  The link is not on the tag itself, because a link inside a `<summary>` is a
  control inside a control.
- **`ingest --verify`** (#49) checks workbooks against the manifest's
  checksums before a re-parse, and names any edition a re-parse would drop. It
  replaces the script that was in the monthly routine.
- **Headings outside folded sections** (#50). A `<summary>` is exposed as a
  button, and some screen readers leave a heading inside it out of the page's
  list of headings. The purpose sections, an earlier version's text and "Cite
  this page" now put the heading above, and the toggle under it reads "Show"
  or "Hide", completed for a screen reader with the section's name
  (`_fold.html`). Printing opens every section and hides the toggles. Other
  folded parts, such as "Show the change", have no heading and are unchanged.

### Release views

Issue #47, built in September 2026. The facts store holds every file released,
104,451 rows from April 2016, one per file with its month and opt-out flag.
Four views are built from them at build time (`pipeline/releases.py`), and
nothing in the store changed:

1. **A release check.** Files per agreement, dataset and month must add up to
   the per-dataset totals the pages show, or the build stops.
2. **A timeline on each agreement page**: a strip per dataset marking the
   months with files, over the terms of the agreement's versions, with a
   table of files by dataset and year.
3. **A Files released page**, in the main menu: agreements receiving files
   and files released each month, from January 2020, and the same two charts
   on each dataset page. Agreements come first because files are concentrated:
   100 of the 983 agreements with files hold 60% of them.
4. **"No files recorded"**, the opt-outs filter's existing option, now says
   what it does and does not mean.

The charts are positioned HTML, not script, and every value is also in a
table. What follows were the rules and measurements they were built to.

#### What release data can and cannot say

These rules hold for every release view.

**The claim not to make.** Of 1,950 agreements in the September 2026 edition,
983 have had files released, 651 expired with none recorded, 257 have run over
a year with none, and 59 are too recent to tell. "Half of these agreements
never resulted in any data being shared" is false. A release row records a
file released externally by DARS, which is one of several ways data reaches an
applicant. The DARS team confirmed that position in September 2026: the
release sheet does not cover system access, such as access granted in NHS
England's own Secure Data Environment and its predecessors.

**Out of scope, and so never implied:**

- access granted in NHS England's own systems;
- onward sharing by a recipient. 91 of 1,950 agreements permit sublicensing,
  and nothing downstream of them is recorded;
- NHS England's internal flows from 1 February 2023, which left this register
  at the NHS Digital merger (`sources.MERGER_EDITION`);
- releases published in NHS England's other registers (internal uses, National
  Back Office, NDRS, the ONS register for the Public Health Research Database,
  COVID-19 non-DARS), and the Data Sharing Framework Contracts above individual
  agreements.

**Wording:**

- "No files recorded as released under this agreement", never wording that
  says data was not shared.
- Every release view says it covers files released externally by DARS, and
  links to the About page's caveat (`_release-scope.html` does this).
- Release history runs from April 2016 and change history from July 2021. They
  are never described as one span.
- A sublicensing agreement's releases say onward sharing is permitted and not
  recorded here.
- The February 2023 departures are labelled wherever agreements leaving the
  register are counted.

The store keeps each release under a `channel`, today always `"file"`, so a
second kind of release from another source could sit beside these rather than
be merged into them.

#### What the release data allows

Measured on 2026-09-29, from the store and the September 2026 edition.

- **Count an edition's files, not the store's rows.** The store holds 145,325
  rows for 104,872 distinct files, because a relabelled dataset's files are
  recorded again under the new name. Read through `read_edition`, September
  2026 reports 104,451. A register-wide count must come from one edition's view,
  as every page does now.
- **Recent months are complete.** 99% of files first appear in the edition
  published the month after they were released, so an edition's last month
  (August for the September edition) can be shown as final. A month is never
  counted before its first edition exists.
- **The years before 2019 are thin, and not because of departures.** September
  2026 lists 206 files released in 2016, 541 in 2017 and 980 in 2018, then
  7,684 in 2019; the July 2021 edition already had 206, 543 and 980. A chart
  starting in April 2016 would read as data sharing rising eightfold in 2019.
  Coverage also fills in through 2019: agreements receiving files rise from
  28 in January to 152 in July, where from 2020 they run at a median of 215.
  So the charts start in January 2020 (`releases.CHART_START`) and the months
  before are in the tables. Why the early years are sparse is a question for
  the DARS team (below).
- **Agreements differ by orders of magnitude.** Of the 983 agreements with files,
  the median has files in 3 months across 3 datasets, 247 in a single month; the
  largest span 93 months and 26 datasets, and one agreement has 4,912 files. A
  timeline has to read at both ends. Each version's `releases` already holds a
  `months` count per dataset, which the timeline is drawn from.
- **Pages have room, with care.** The median agreement page is 58 KB; the largest
  is 1.3 MB. A strip per dataset adds a few KB, and only months with files get
  a mark; a table of every month would not fit the largest, so the table is by
  year.
- **Step 4 was partly built.** The agreements list's opt-outs filter already
  had a "No files recorded" option (967 agreements), from `privacy.py`, so it
  gained the wording above rather than a filter of its own.

### Dataset names

Part of #25, built in #54 in September 2026. The register relabels datasets,
and three things followed from how the site had handled it:

- **Renames in two steps.** SGSS and MHCYP were each renamed twice and
  recorded as two alias groups, and a name was resolved only one step, so the
  January 2023 changes page showed 97 dataset removals that were a rename.
  Every name now resolves to the end of its chain, a loop is refused, and a new
  rename joins the group its old name is in.
- **Titles.** An alias group's canonical name was the longest spelling, which
  titled 15 pages with names the register had dropped. The canonical name now
  makes only the page's address, which outlasts renames; the page is titled
  with the spelling its agreements' latest versions use most, and lists the
  others.
- **Finding renames.** `datasetcheck` read every workbook from `data/raw/`,
  which exists only where they were downloaded, and was not in the monthly
  routine. It now reads the store in seconds, is step 4 of the routine, and
  warns in CI.

It cannot decide two names that are both in use in one edition; those go to a
person (#55).

### Searching the purpose text

Issue #21, built in September 2026. What follows was the plan, kept because its
measurements still decide how a search matches words. When it was written, the
search on the agreements list matched the title, reference, organisation and
dataset names, never the objective, activities, outputs and benefits, which
are where an agreement's subject is. Measured on the September 2026 edition:

| Search | Matches today | With the purpose text |
| --- | ---: | ---: |
| dementia | 10 | 123 |
| pharmaceutical | 0 | 209 |
| police | 0 | 167 |
| insurance | 0 | 27 |
| machine learning | 3 | 59 |

#### What the measurements rule out

- **Putting the text in the page.** The latest versions' prose is 41 MB, a
  median of 21,000 characters an agreement. Even reduced to each agreement's
  distinct words it would add 2.6 MB gzipped to an agreements page that is
  223 KB today, and the HES APC dataset page would gain 1.3 MB.
- **Matching substrings, as the search does now.** Across that much text,
  short searches match everything: "ai" is in 1,942 of 1,950 agreements
  ("maintain", "detail"), "hiv" in 744 ("archive"), "art" in 1,926. Searches
  must match words: a whole word under four letters ("ai" 37, "hiv" 18), and
  the start of a word from four letters, so "pharma" finds 525 and "diabet"
  537.
- **Adding "s" to every short word.** Whole-word matching would miss "GPs"
  when someone searches "GP", but letting any short word also match itself
  plus "s" takes "ha" from 8 agreements to 1,871 ("has"), "doe" from 1 to 874
  ("does") and "los" (length of stay) from 16 to 137 ("loss"). The plurals
  worth matching are acronyms, and the text shows which those are: they are
  written in capitals with a lower-case "s".
- **Earlier versions' text.** The page shows the latest version, and a match
  only in superseded text could not be seen on it: "marketing" is in 106
  latest versions and 248 including earlier ones.

#### What was built

All four steps (`pipeline/search.py`, `assets/filter.js`,
`assets/highlight.js`).

1. **An index built with the site**, one JSON file per first character of the
   word (36 files, 927 KB gzipped in all, a median of 19 KB and at most 87 KB).
   Each maps a word to the agreements whose latest version uses it. Every word
   is kept: leaving out the commonest would make a search for "nhs" find
   nothing, and a word in more than one agreement in twelve is stored as a
   bitset, which keeps those small. Titles, references, organisation and dataset names go in too, so
   one set of word rules covers the whole search. Apostrophes are dropped from
   words, so "kings college" finds "King's College" (121 agreements; none today).
   An acronym's plural indexes as the acronym too, judged per agreement from
   how its own text writes the word: "GPs" also indexes as "gp", and "GP"
   written in capitals also as "gps". "gp" then finds 899 agreements (872 as
   a whole word alone) and "gps" 900 (392); "icbs" 734 (248), "ccgs" 550 (476).
   Ordinary words are untouched ("ha", "doe" and "los" match as before), and
   so is "mri", although the register also has "MRIS", a different acronym
   in capitals. Short ordinary plurals are not matched: "age" does not find
   "ages".
   The files sit under the edition's name, so a cached index never answers for
   another edition.
2. **The agreements list fetches the shards a search needs** when someone
   types, and caches them, so a page that is never searched loads nothing more
   and a two-word search usually costs one or two files. If the index fails to
   load, the search falls back to the text each row shows: title, reference,
   organisation and type. The rows carry no search text of their own, which
   was a third of the page.
3. **The organisation and dataset tables** use the same files, which the
   browser has already cached if the visitor searched elsewhere first.
4. **Show why a row matched.** A row found only in the purpose text has
   nothing on screen explaining the match, so while a search is active its link
   carries it (`?q=dementia`), and the agreement page highlights the words,
   opens the purpose sections they are in and scrolls to the first. The plan
   was a text fragment (`#:~:text=`), but that matches whole words only, so it
   could not show "pharmaceutical" for "pharma", and a page cannot read it to
   open a collapsed section in every browser.
5. **Best matches first, and a reason on each row** (December 2026, after
   the information design review). Each shard also lists, per word, the
   agreements using it in what a row shows (`heading`: title, reference,
   organisation, datasets) and those using it only in a passage saying what
   the data will not be used for (`negated`: "The Data will not be used for:
   - Marketing, sales or insurance purposes"). With a search, rows are ordered
   heading matches, then purpose-text matches, then negated ones, keeping the
   page order within each; a column sort the reader chose wins. Rows found
   only in the purpose text say so under the title, and negated ones say
   "Only mentioned as something the data will not be used for". Measured on
   the December 2026 edition: "insurance" 29 agreements, 11 negated;
   "marketing" 105, 56 negated. The negation rule (`search.NEGATION`) is a
   heuristic: a negated verb ("not", "never", "cannot", "nor" within 40
   characters of "used", "shared", "sold", "provided" and so on) covers the
   rest of its sentence, or, where its line ends in a colon, the list down to
   the next blank line. A word also used outside such a passage is an
   ordinary match.
6. **Everyday words** (`search.LAY_TERMS`). The organisation and dataset
   shortcut also matches everyday terms for the datasets people ask about
   most ("GP records", "A&E", "deaths", "prescriptions"), and the search
   drops question words ("who has my") unless nothing else is left, and reads
   "A&E" as "accident emergency" rather than "a" and "e". The shortcut and
   the result count sit under the search box, above the filters.
