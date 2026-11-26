# IMPROVE.md: what would most improve ie-grid-pipeline

> **OWNER DECISION before merging (added by implementer run-01, I-03).** `RIGHTS.md` records 15 of its 20 sources as class d (no reuse terms, or terms not readable by a plain request), and their data is in tracked files of this public repo: `derating.csv` (SEM-O, 564 rows), `adequacy.csv` and `plan_editions.csv` (EirGrid/SONI AIRAA and GCS tables), `external_checks.csv` (IEA Wind), and short quoted extracts with URLs in `resolutions.csv`, `cited_counties.csv` and `cited_stations.csv`. Nothing was moved or deleted. Also: class b for the EirGrid and ESB Networks lists rests on the owner's report of written permission, whose wording is not in the repo. See `RIGHTS.md` and `PARKING.md` (2026-11-21).

Written 21 November 2026 in the worktree `~/Projects/_improve/ie-grid-pipeline`, branch `improve/run-01`, cut from `origin/main` at `02feb5b`. No code was changed in this session; this file and a few `PARKING.md` lines are the only edits. A separate implementer builds the items marked **implement in this run: yes**, working only from what is written here.

## 1. State

### Commit read

`02feb5b Merge #9: Map labels off their circles; technology axis fits the data` (origin/main). The repo is public. 40 commits read back to `0afe81a` (repo files, licence, notice). Remote branches: `origin/main`, `origin/docs/plain-readme-charts`, `origin/no-actions`, `origin/paper-figures`, `origin/paper-figures-polish`. All four feature branches are 0 commits ahead of `origin/main` (merged; 14, 16, 3 and 1 behind).

### Checks run here, exact results

```
env -u VIRTUAL_ENV uv run pytest -q        594 passed, 46 skipped in 57.19s
env -u VIRTUAL_ENV uv run ruff check       All checks passed!
cd site && PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD=1 pnpm install --frozen-lockfile   ok
cd site && pnpm test                       Test Files 1 failed | 2 passed; Tests 1 failed | 26 passed (27)
cd site && pnpm exec tsc --noEmit          clean (exit 0)
```

The 46 skips, by reason (`pytest -rs`):

| skipped | reason | where |
|---|---|---|
| 16 + 1 + 1 | no weekly report in `data/reports` | `tests/test_paper_figures.py:27,39,56` |
| 6 | no store in `data/` | `tests/test_paper_figures.py:68` |
| 1 | no weekly report | `tests/test_readme_charts.py:32` |
| 6 + 5 | raw PDF not on this machine | `tests/test_parse.py:143,173` |
| 5 + 1 + 1 | the document is not in `data/sources` | `test_plan_score.py:47`, `test_derating.py:63`, `test_adequacy.py:44` |
| 1 + 1 | the 2017 / 2023 ESB lists not on this machine | `tests/test_esb_legacy.py:65,76` |
| 1 | ECP-2.5 file not on this machine | `tests/test_ecp.py:63` |

`data/` is git-ignored and absent in the worktree, so every chart and figure test skips here. That is by design, but it means the house-style lint never runs on a clean clone (I-02 fixes this).

**The one failing site test.** `site/tests/look.test.ts` ("base.css is the record's") compares `site/styles/base.css` byte for byte with `~/energy-forecasting/site/styles/base.css`. The record's file gained 180 lines of `/scoreboard` page rules at its commit `52294ce`; this repo's file is the first 180 lines of it, unchanged (`diff` shows only `180a181,360`). `tokens.css` still matches. So `ops/check.sh` is red on the owner's machine through no fault of this repo (I-01).

### What works

- The pipeline is complete end to end: ingest (page scan, hash dedup, as-of from the PDF text, Last-Modified as the publication estimate), load (parse gated on the printed total, the ref set and the voltage-line count), backfill from the Internet Archive, counties, OSM grid, report (JSON + one-page PDF), README charts through `paper_style`, static Next.js dashboard, weekly run with a run log.
- Vintage keeping is sound for a point-in-time record: `publication` is insert-only, unique on `(source_id, sha256)`, with `as_of`, `published_at` (+ basis), `ingested_at`, and `fetched_from` / `first_captured_at` for archived editions (`src/iegrid/store.py:30-45`). Reports are written as `<date>T<HHMM>[SS].json`, never overwritten (`report.py:567-583`). Parser versions coexist (`project_row` keyed on `parser_version`).
- Parser robustness is good where it matters: a missing list, a vanished as-of phrase or a layout the gate refuses all surface loudly (`ingest.Summary.missing_sources` -> run `failed`; `load.newest_unparsed` reports a newest edition that does not parse on every run, `load.py:150-172`).
- All 16 README charts draw from the site's test fixture `site/tests/fixtures/report.json` and pass `paper_style.lint(fig, axis_labels=True)` with no findings (checked here: `lint failures: {}`).
- Eleven analysis layers, each with a README, tests and a decisions log (`docs/layers/00-decisions.md`). Layer 11 is the one scored piece: the system operators' expected new conventional plant against a named naive benchmark (everything awarded arrives in its award year), out of sample by data-freeze date.
- Rights hygiene: no raw PDFs or store in git; no `.env` or token tracked; the ENTSO-E wind capture mentioned in `PARKING.md` and `00-decisions.md` is not in the repo (grep finds only those two mentions).

### What is stale

- `docs/README.md:15` says the figures use "serif type of 6 to 9 pt"; `paper_style.py` and `docs/FIGURES.md:9,25` are sans-serif (house look v4).
- `.gitignore:1` says raw PDFs stay local "until the licence is checked (PARKING.md)"; the licence was answered on 2026-10-29. They stay local because they are not redistributed.
- `PARKING.md` still carries a dozen entries written while the repo was private ("before g7 goes public", "g7 is private by the owner's choice", "repo name and visibility"), with no note that the repo has since gone public and the page's `noindex` / 127.0.0.1 position is now the only remaining choice.
- `PARKING.md` 2026-10-29: "Not yet recorded: the exact scope and any credit wording they required" for ESB Networks' and EirGrid's permission. Still unrecorded.
- There is no `RIGHTS.md` and no root `RISK.md` (both are in the owner's section 4 layout). Rights live in `NOTICE`, `PARKING.md` and the `source_url` columns of eight CSVs. The only risk file is `docs/layer-connected-risk.md` (one layer).
- `site/styles/tokens.css` uses `--text: #0B1F3A` and `--text-muted: #5B6878`, copied byte for byte from `~/energy-forecasting/site` (a test enforces this), while `house_style.json` and `paper_style.TOKENS` say `#333333` / `#808080`. Two sources of truth for the same tokens, across repos; an owner call (I-15).
- `src/iegrid/report.py:526,551` draws a legend box and calls `fig.savefig` on the one-page status PDF. The guard test exempts it on purpose (`SAVEFIG_OK`); it is a report page, not a figure. Noted, not an item.

### The 4 unpushed local commits (main checkout, not touched)

`git -C ~/Projects/ie-grid-pipeline log --oneline origin/main..main`:

```
8a16f3d Shared-style test: base.css may gain page-only rules after the shared prefix
c8dc0d8 Layer 12 wording: correct the ranges by era, label untested claims, state the gate's 11 lists vs 8
0388977 Layer 12: conversion by technology on the distribution lists; the pre-registered test is null
4c22335 Layer 12: risk analysis and pre-registration for conversion by technology
```

- They are **not in origin in any form**: `git ls-tree -r origin/<branch> | grep layers/12` is empty for all five remote branches, and no remote branch is ahead of `origin/main`.
- Local `main` is also 13 commits **behind** `origin/main` (the paper-figure work, PRs #8 and #9). Two origin commits were written knowing layer 12 was elsewhere: `cbd014c Docs: drop the layer 12 command, which this branch does not carry` and `9f54e8d Paper-figure test: leave the layer 12 chart to the branch that carries layer 12`.
- Content: `docs/layers/12-conversion/` (PREREG.md with `.sha256` and an OpenTimestamps `.ots`, RISK.md, README), `src/iegrid/conversion.py` (350 lines), `tests/test_conversion.py` (156 lines), `docs/img/conversion.png` (PNG only, no `.pdf`/`.tex`: drawn before `paper_style`), a README paragraph, a decisions entry. Finding: a pre-registered test of technology-specific conversion rates on ESB's lists is **null** (won 1 of 4 test lists).
- `8a16f3d` is the fix for the failing site test above.
- **Owner decision (I-07):** push these as a branch and open a PR onto `origin/main`, redrawing `conversion.png` through `readme_charts` so `test_paper_figures` passes; or drop them. Nothing here pushes.

### Stale worktree

`git worktree list` shows `/private/tmp/claude-501/-Users-birkan/dac0bf0d-.../scratchpad/ie-grid-wt` on `docs/plain-readme-charts` at `73a865e`, marked **prunable** (its directory is gone). Left alone; `git worktree prune` was not run. The owner can prune it any time; the branch is merged (PR #7).

### desk-core (private, `~/Projects/_runs/desk-core/research`)

Read only. Worth standing on, by vendoring (this repo is public, desk-core is private, so no path dependency):

- `rights.py` (Q-214 matrix + P-02 guard): the shape of RIGHTS.md and a linter. I-03 borrows the column layout and the rule "a source with no row is class d", not the code.
- `charts/house_style.py` is the same family as the vendored `paper_style.py` here (already present).
- `pit.py` (parquet point-in-time store) and `prereg.py` (hash-before-results) overlap with what this repo already has in DuckDB and in layer 12's PREREG.md. Not worth replacing a working store.
- `ledger.py` (forecast ledger: freeze, hash, score) would matter only if the owner decides to make any call at all (I-09, owner's call).

## 2. Ideas, ranked

### I-01 Make the site's look test accept the record's page-only rules

- **Problem.** `site/tests/look.test.ts:12-16` requires `base.css` to equal `~/energy-forecasting/site/styles/base.css` byte for byte. The record added `/scoreboard` rules after line 180 (its commit `52294ce`), so `pnpm test` fails (1 of 27) and `ops/check.sh` is red on the owner's machine. Evidence: `diff site/styles/base.css ~/energy-forecasting/site/styles/base.css` -> `180a181,360` only.
- **Proposal.** In `site/tests/look.test.ts`, keep `tokens.css` byte-equal. For `base.css`, assert that this site's file is a prefix of the record's (`record.startsWith(ours)`), and that the record's extra text, if any, contains no `:root` or `--` token definitions (so a token change in the record cannot hide behind the prefix rule). Keep the `skipIf` when the record is not on the machine. Mirror the intent of the unpushed commit `8a16f3d` (read with `git -C ~/Projects/ie-grid-pipeline show 8a16f3d`); do not copy the owner's checkout.
- **Desk-seat value.** None directly; it makes the pre-merge check truthful again.
- **Effort.** 0.5 h. **Risk.** If the owner later pushes `8a16f3d`, this edit conflicts in one file; trivial to resolve.
- **Acceptance test.** `cd site && pnpm test` -> `Tests 27 passed (27)`; `pnpm exec tsc --noEmit` clean. Hand check: with `RECORD_SITE` pointed at a temp dir whose `base.css` is ours plus `\n.x{color:var(--state-miss)}`, the test passes; with ours plus `:root{--text:#000}` it fails.
- **Rights impact.** None.
- **Implement in this run: yes.** Small, local, no choice to make.
- **Status: done in a54c504. site: 30 passed (27 plus 3 tests of the rule itself), tsc clean; hand check with RECORD_SITE: appended var(--state-miss) rule passes, appended :root{--text:#000} fails**

### I-02 Run the chart lint on a clean clone from the committed report fixture

- **Problem.** 19 of the 46 skips (`test_paper_figures.py:27,39,56`, `test_readme_charts.py:32`) need `data/reports/*.json`, which is git-ignored. So the house-style lint on the 16 README charts never runs on a fresh clone or in a worktree. `site/tests/fixtures/report.json` (60 KB, already committed, report of 2026-10-28) is a complete report: `readme_charts.build_all(Path("site/tests/fixtures/report.json"), out)` draws all 16 charts and every one passes `ps.lint(fig, axis_labels=True)` (checked here).
- **Proposal.** In `tests/test_paper_figures.py` and `tests/test_readme_charts.py`, replace the `REPORTS` discovery with a helper (put it in `tests/conftest.py`): the newest `data/reports/*.json` when present, else `site/tests/fixtures/report.json`. Drop `needs_report` for the three README-chart tests and the generator test; keep `needs_db` on the six stone-exhibit tests. Note in `docs/README.md` ("Figures") that the fixture is the fallback report for the figure tests and how to regenerate it (`uv run python -m iegrid.report`, then copy the newest JSON over the fixture and re-run the site tests).
- **Desk-seat value.** Every chart rule the owner set (no red/green, 6 to 9 pt, units on axes, caption with source and as-of) is now enforced on every machine, not only the one with the store.
- **Effort.** 1 h. **Risk.** The fixture ages; when a chart gains a field the fixture lacks, the test fails on a clean clone. That is the desired signal: the fixture then needs regenerating from a real report, and the implementer should write that one-line instruction into `docs/README.md`.
- **Acceptance test.** `env -u VIRTUAL_ENV uv run pytest -q` -> `613 passed, 27 skipped` (594 + 19 and 46 - 19). `uv run pytest tests/test_paper_figures.py -q` shows 18 passed, 6 skipped (the store ones). Two runs from the fixture write byte-identical `.pdf/.png/.tex` (the existing `test_two_runs_write_the_same_bytes`, now running).
- **Rights impact.** None new: the fixture is already public in the repo and carries derived numbers plus the project names the page already shows under the recorded permissions.
- **Implement in this run: yes.**
- **Status: done in 18ae55b. pytest 613 passed, 27 skipped; ruff clean; test_paper_figures 18 passed, 6 skipped (store)**

### I-03 Write `RIGHTS.md` and tie every cited source to a row

- **Problem.** The repo is public and has no `RIGHTS.md`. Rights are spread over `NOTICE`, nine `PARKING.md` lines and the `source_url` columns of `src/iegrid/data/*.csv`, which cite 16 hosts: `www.sem-o.com` (564 rows of de-rating factors), `www.eirgrid.ie` (133 rows: AIRAA and GCS tables), `cms.eirgrid.ie`, `www.esbnetworks.ie`, `www.pleanala.ie`, `iea-wind.org`, `www.ssethermal.com`, `www.highlandradio.com`, `www.irishlegal.com`, `www.irishexaminer.com`, `www.westmeathexaminer.ie`, `www.offalyexpress.ie`, `www.eplanning.ie`, `neoen.com`, `excavations.ie`, `esb.ie`. Plus, from code: OpenStreetMap Overpass and Nominatim (`grid.py`, `region.py`), the Internet Archive CDX and Wayback (`backfill.py`), and the two publishers' pages (`sources.py`). Under the owner's rules nothing with unread terms belongs in a public repo, and the SEM-O packs' and EirGrid's AIRAA/GCS terms were never recorded as read (only the numbers were read at source).
- **Proposal.** Create `RIGHTS.md` at the root in desk-core's column layout: `source_id | name | what is used | licence, as read | class | credit line | where it appears (files) | read on | read by`. Classes as the evidence in the repo supports them, no guessing:
  - EirGrid contracted/connected lists and ECP joint results: **b** (written permission recorded 2026-10-29; credit "Supported by EirGrid Group Data"; `NOTICE`).
  - ESB Networks DSO lists and ECP results: **b** (written permission; credit "(c) ESB Networks, used with their permission"). Add the line "scope and wording of the permission not yet recorded; see PARKING 2026-10-29".
  - OpenStreetMap (Overpass, Nominatim): **b**, ODbL 1.0, credit "(c) OpenStreetMap contributors"; note the Nominatim usage policy (cached answers in `data/osm/`, one query per name).
  - SEM-O Initial Auction Information Packs (`derating.csv`): **"d (terms not read at source); numbers quoted as cited facts with page and date"**, owner to read sem-o.com terms.
  - EirGrid/SONI AIRAA and GCS tables (`adequacy.csv`, `plan_editions.csv`): same wording as SEM-O; EirGrid's Open Data Licence covers "datasets in the libraries" and it is unstated whether these PDFs count (`PARKING.md` 2026-10-28, first entry).
  - IEA Wind TCP 2022 Ireland chapter: one figure quoted with its sentence; **c-like quotation with citation**, terms not read.
  - An Bord Pleanála / eplanning / company pages / newspapers (`resolutions.csv`, `cited_*.csv`): short quotations with URL and date, used as evidence for a row; mark "quotation, cited".
  - Internet Archive: a fetch channel, not a data source; one row saying so.
  - This repository's own computations: **a**.
  Then `tests/test_rights.py`: (1) parse every `src/iegrid/data/*.csv` `source_url` column, collect hostnames with a leading `www.` stripped, and assert each appears in `RIGHTS.md` (in a `hosts` column or in the row text); (2) assert `RIGHTS.md` has the class column and every class is one of a, b, c, d; (3) assert every row whose class is `d` carries the phrase "owner to read" so a d-row can never be silent. Also add `RIGHTS.md` to the "Data and licence" paragraph of `README.md` and to `docs/README.md`.
- **Desk-seat value.** Question 4 ("can it be shown privately even if its data can't be published") is only answerable with a rights register; a public repo without one is the one thing a reviewer will ask about first.
- **Effort.** 2.5 h. **Risk.** Writing "terms not read" about SEM-O and EirGrid documents in a public file is honest but conspicuous; it is also the only correct state until the owner reads them (PARKING line added).
- **Acceptance test.** `uv run pytest tests/test_rights.py -q` -> 3 passed. Hand-worked: the host set from the CSVs has 16 members before and after stripping `www.` (no two hosts differ only by `www.`; `cms.eirgrid.ie` keeps its prefix, so list it under the EirGrid row explicitly), and the test's missing-hosts list is empty. Planting a row in `resolutions.csv` with `https://example.org/x` makes test (1) fail naming `example.org`.
- **Rights impact.** This is the rights item. It publishes no new data.
- **Implement in this run: yes.**
- **Status: done in 269e4c2. pytest 617 passed, 27 skipped (4 new rights tests, one more than the 3 specified: a planted-host test); ruff clean. 20 sources: a 2, b 3, d 15. Class d data in tracked files: see the owner-decision note at the top of this file**

### I-04 Write the root `RISK.md`

- **Problem.** Section 4 of the owner's starter asks for `RISK.md` "written before building". The only risk file is per-layer (`docs/layer-connected-risk.md`, and layer 12's unpushed one). The real risks are known from the record (`PARKING.md`, `00-decisions.md`) but not in one place: a publisher changes a file name (caught: `missing_sources` -> failed), the as-of phrase (caught: ingest error), the table layout (caught: load gate; retried only on a parser bump), a list moving from PDF to XLSX or an HTML table (caught only as "missing"); Last-Modified disappearing (published_at falls to ingest time, flagged); an archive re-upload dating a 2008 file 2015 (known, unflagged); no correction path for a mis-dated publication (store is insert-only); no backup of raw PDFs or the store outside one machine; DuckDB single-writer lock versus an open notebook (mitigated by snapshots); the record (`energy-forecasting`) moving under the look test (I-01); hard-coded numbers in prose (mitigated by the site's perturbation test; not for README prose); the ESB permission scope unrecorded; `uv run --active` in a worktree.
- **Proposal.** `RISK.md` with one table: risk | how it shows | what catches it today (test or gate, by file) | gap | owner. Keep to one page; link each per-layer risk file. Add a "Checks before a merge" line pointing to `ops/check.sh` and the worktree form `env -u VIRTUAL_ENV uv run ...`.
- **Desk-seat value.** A desk asks "what breaks this feed" before "what does it say".
- **Effort.** 1.5 h. **Risk.** None.
- **Acceptance test.** File exists; `tests/test_rights.py` (I-03) or a two-line `tests/test_docs.py` asserts `RISK.md` names every `source_id` in `sources.SOURCES` (8) so a new list cannot be added without a risk line. Hand count: 8 source ids present.
- **Rights impact.** None.
- **Implement in this run: yes.**
- **Status: done in e7dca3e. pytest 618 passed, 27 skipped; ruff clean. 8 source ids present in RISK.md**

### I-05 Vocabulary canary for technology labels, and the "Autoproduce r" alias

- **Problem.** Technology grouping is a fixed dictionary (`exhibits.TECH_GROUP`, `exhibits.py:38-54`; `derating.py:169-175`). Any label the publishers introduce or respell falls silently into "Other" or "left alone". The fixture already shows one: `"Autoproduce r"` 288 MW (`site/tests/fixtures/report.json`, `firm_capacity.left_alone`), a mid-word PDF wrap recorded in `PARKING.md` 2026-10-28 and printed as-is on the page. A new label such as "Hydrogen" or "Battery Energy Storage System" would move hundreds of MW between groups with no run-log note, and the load gate (which ties MW, not words) would pass.
- **Proposal.** New `src/iegrid/vocab.py`:
  - `ALIAS = {"Autoproduce r": "Autoproducer"}` and `canon(label) -> str` (strip, collapse spaces, apply ALIAS). Use it in `exhibits.group`, `derating`'s class lookup and `left_alone` label, and in `report._by_technology`. Do not change the parser or `PARSER_VERSION` (that would re-parse every edition).
  - `KNOWN = set(TECH_GROUP) | the derating class keys | {"Autoproducer", "Biomass", "Hydro", "Wave", "LFG", "Biogas", "Biogas + AD", "CHP", "Synchronous Condenser", "Celtic Interconnector", "Temporary emergency generation (out of market)", "Demand", "Wind (Offshore)"}` (seed from the fixture's `left_alone` and the parser docstring; the implementer adds what `TECH_GROUP` and `derating` already know).
  - `unknown_labels(con) -> list[tuple[source_id, as_of, label, mw]]` over the latest live contracted editions (`store.LATEST_LIVE`, `parser_version = PARSER_VERSION`), labels not in `KNOWN` after `canon`, with their summed MW, ordered by MW desc.
  - `weekly.steps`: after the load, call it; each hit becomes a note `new technology label: "<label>" <mw> MW on <source_id> (<as_of>)` and sets the run to `attention` (via `run.flag(..., "attention")`), so the next week's canary fires until someone adds the word to `KNOWN` or to `TECH_GROUP`.
- **Desk-seat value.** A desk screen that silently rebuckets 288 MW is a screen nobody trusts; this is the cheapest data-health check the repo lacks.
- **Effort.** 3 h. **Risk.** The first real run after a publisher adds a word marks itself `attention` for a week. Intended. The alias changes one label string in `firm_capacity.left_alone`; the site fixture is static so site tests are unaffected; regenerate the fixture when the owner next runs the report.
- **Acceptance test.** `tests/test_vocab.py`, in-memory store using the `pub`/`add` helpers pattern from `tests/test_derating.py:81-83`:
  1. rows `Wind 100`, `Solar 50`, `Hydrogen 50` on a live `eirgrid.tso_contracted_nonwind` edition -> `unknown_labels(con) == [("eirgrid.tso_contracted_nonwind", <as_of>, "Hydrogen", 50.0)]`.
  2. the same rows with `Hydrogen` replaced by `Autoproduce r` -> `[]`, and `canon("Autoproduce r") == "Autoproducer"`, `exhibits.group("Autoproduce r") == "Other"`.
  3. an archived edition (`fetched_from` not null) with `Hydrogen` -> `[]` (only live editions are checked).
  4. in `tests/test_weekly.py`, stub `vocab.unknown_labels` to return one hit -> `run.status == "attention"` and the note text contains `new technology label: "Hydrogen" 50.0 MW`; stub it to `[]` -> the quiet-week test still gives `ok`.
  `derating` test: `left_alone` for a row labelled `Autoproduce r` reads `Autoproducer`.
- **Rights impact.** None.
- **Implement in this run: yes.**
- **Status: done in 64725f6. pytest 625 passed, 27 skipped (7 new tests: 6 in test_vocab.py, 1 in test_weekly.py; 6 and 1 rather than the 5 specified); ruff clean; site 30 passed, tsc clean. A hit is flagged through run.flag, so it lands in run_log.problems as 'new technology label: ...' (not run.notes). The canary runs inside weekly.steps only: no scheduler**

### I-06 Stale-text sweep

- **Problem.** `docs/README.md:15` "serif type" (the look is sans-serif, `docs/FIGURES.md:9`); `.gitignore:1` comment says the licence is unchecked; `PARKING.md` has no marker that the repo went public, so eleven entries read as if publication were still pending; `README.md` "Running it" does not name `ops/check.sh`, the worktree form of `uv run`, or the figure-test fallback (I-02); `README.md` "Data and licence" does not point to `RIGHTS.md` (I-03) or `RISK.md` (I-04).
- **Proposal.** Edit those lines. In `PARKING.md`, add one dated line at the top of the list, not rewriting old entries: "2026-11-21 | The repo is public since the paper-figure PRs; entries below that say 'before the repo goes public' are history. Still open: the page's `noindex` and 127.0.0.1-only serving, and recording the publishers' permission wording | owner | publish".
- **Desk-seat value.** A reader who finds "serif" and "licence unchecked" stops trusting the rest.
- **Effort.** 0.5 h. **Risk.** None.
- **Acceptance test.** `grep -n "serif type" docs/README.md` returns only "sans-serif"; `grep -c "until the licence is checked" .gitignore` -> 0; `grep -c "ops/check.sh" README.md` >= 1; `grep -c "RIGHTS.md" README.md` >= 1 (after I-03). `uv run pytest -q` still passes (`test_readme_charts` reads the README).
- **Rights impact.** None.
- **Implement in this run: yes.**
- **Status: done in 476c7db. pytest 594 passed, 46 skipped; ruff clean. The RIGHTS.md and RISK.md pointers in README.md landed with I-03 and I-04**

### I-07 The four unpushed commits: layer 12 and the look-test fix (owner decision)

- **Problem.** Described in State. Local `main` is +4/-13 against origin; the four commits are nowhere on the remote; `docs/img/conversion.png` on them is a PNG without `.pdf/.tex` and would fail `test_paper_figures` once added to `readme_charts.CHARTS`.
- **Proposal.** Owner: `git -C ~/Projects/ie-grid-pipeline branch layer-12-conversion main`, push that branch, open a PR onto `origin/main`, resolve the merge (README paragraph, `00-decisions.md`, `PARKING.md`), add a `conversion` chart function to `readme_charts.py` so the figure is redrawn through `paper_style` with its `.tex` caption, and drop `8a16f3d` if I-01 is merged first. Then reset local `main` to `origin/main`. Alternatively drop the branch; the PREREG `.ots` proof is the part worth keeping either way.
- **Desk-seat value.** Layer 12 is the repo's only pre-registered, hashed-before-results test; a null result published is exactly what the owner's section 6 asks for.
- **Effort.** 2 h owner + 2 h implementer after the owner's choice. **Risk.** Rewriting pushed history is banned; this plan only adds a branch.
- **Acceptance test.** After merge, `uv run pytest -q` includes `tests/test_conversion.py` passing and 17 charts in `readme_charts.CHARTS` all passing the lint.
- **Rights impact.** None new (derived rates only, per its PREREG "only derived numbers, no project rows").
- **Implement in this run: no.** Needs a push and an owner choice.

### I-08 Queue-to-capacity timeline: auction-backed MW by delivery year

- **Problem.** The repo answers "how much, what moved, what is stuck", but not the question a power desk asks of this queue: of the MW that holds a capacity-auction contract, how much is still unconnected for each delivery year, and how far off is the year. The data is already there: `project_row.processing_type` carries labels like `T-4 2027/2028` (`parse.py` docstring; `metrics.route` already recognises `T-\d`), the lists give signed month and status, and layer 9 gives the de-rating factor.
- **Proposal.** `src/iegrid/capacity_years.py`: parse the capacity year from `processing_type` (`T-4 2027/2028` -> `2027/28`, delivery 1 Oct 2027); per capacity year on the latest live editions: projects, nameplate MW, de-rated MW (layer 9 factors, low and high), months from the newest list's as-of to the delivery date, median months since first signed month. Report field `capacity_years` (optional, like the layer fields), a README chart `capacity-years` (horizontal bars, de-rated MW by year, a text note of months to delivery), a site section. Benchmark statement in the chart caption: the auction's own delivery date; once a capacity year starts, the share of its MW connected becomes a scored number feeding layer 11.
- **Desk-seat value.** This is the number an Irish power or capacity-market desk trades around (new-build arrival by capacity year); it turns the queue into a dated timeline against the SEM auction.
- **Effort.** 5 to 6 h. **Risk.** Which labels carry a year varies by edition ("T- 2027/28" has the digit missing, `test_metrics.py`); ESB offer types may not carry it; must not be read as a forecast.
- **Acceptance test (when built).** Synthetic rows: `T-4 2027/2028` OCGT 100 MW, `T-4 2028/2029` Battery 100 MW, `ECP-2.3` Solar 50 -> two capacity years, nameplate 100 each, Solar excluded; months to delivery from as-of 2026-08-05 to 2027-10-01 = 14 by `metrics._months` (hand: (2027 - 2026) x 12 + (10 - 8) = 14). Real-data check needs the store.
- **Rights impact.** None new.
- **Implement in this run: no.** Over 4 h and the real numbers cannot be checked without the store.

### I-09 A frozen, benchmarked call on the next list (owner decision)

- **Problem.** Section 6 of the starter: "every forecast has a named benchmark". The repo makes none by design (README, `00-decisions.md` "Honest answer on alpha: No"). The one question that could be called cheaply and scored on a schedule is the next EirGrid contracted total (persistence versus the 12-month trend, frozen and hashed before the list appears), with 72 historical editions to backtest on.
- **Proposal.** Only if the owner wants the repo's stance to change: a `PREREG.md` as in layer 12, a `calls.jsonl` ledger (freeze hash + timestamp), scored by the weekly run. Benchmark: persistence. Pass criterion: Diebold-Mariano after 40 editions, which at EirGrid's cadence is years away, so this would be a paper record for a long time.
- **Desk-seat value.** It would make the project answer question 3 directly.
- **Effort.** 4 h. **Risk.** Contradicts the README's "makes no forecasts" and `00-decisions.md`; a weak signal published is worse than none.
- **Acceptance test.** n/a until chosen.
- **Rights impact.** None.
- **Implement in this run: no.** Owner's choice of stance.

### I-10 Unit-level auction delivery ledger from SEM-O final auction results

- **Problem.** Layer 11 scores aggregate expected MW. The SEM-O final auction results list each awarded new unit with its capacity year and MW; joined to the lists by name and node, that gives a unit-level slippage record and feeds I-08 with awarded (not just listed) MW.
- **Proposal.** New reader for the results files, a `data/auction_awards.csv` with page and date per row, a match gate like layer 12's (MEC within 10%).
- **Desk-seat value.** High: this is the capacity desk's own ledger.
- **Effort.** 8 h. **Risk.** Name matching (the g4 lesson); a new SEM-O document series whose terms are unread (I-03).
- **Implement in this run: no.** New source with an unread licence.

### I-11 Vintage hardening: response headers, re-upload basis, a withdrawal table

- **Problem.** `published_at` is always `vintage_quality = 'estimated'` (`ingest.py:91`); the HTTP headers that justify it are not kept; archive re-uploads (2008 files with a 2015 Last-Modified) carry the same basis label as a live header (`PARKING.md` 2026-10-28); there is no way to correct a mis-dated publication (store insert-only, `PARKING.md` "publication_withdrawn").
- **Proposal.** (a) `publication.response_headers` (JSON text, `add column if not exists`), filled from `fetch.Download` (add a `headers` field); (b) `published_at_basis` gains `'last-modified-reupload'` when `published_at - as_of > 365 days` for archived files; (c) an insert-only `publication_withdrawn(publication_id, reason, withdrawn_at)` that `store.LATEST_LIVE` and every reader respect. (c) changes what every layer reads and is the owner's design call.
- **Desk-seat value.** "First prints, not current vintages" is the owner's rule; the evidence for a vintage should be stored with it.
- **Effort.** (a) 1.5 h, (b) 1 h, (c) 4 h. **Risk.** (c) touches dozens of queries.
- **Implement in this run: no.** (c) is an owner choice and (a)+(b) alone are below the cut; parked.

### I-12 Backup of the raw PDFs and the store

- **Problem.** `PARKING.md` 2026-10-28: "no backup yet". The public repo must not hold the PDFs; the store is one file on one machine.
- **Proposal.** `ops/backup.sh`: `store.snapshot` then rsync `data/raw`, the newest snapshot and `data/reports` to a path in `.env` (`IEGRID_BACKUP_DIR`), by hand. Destination is the owner's choice.
- **Effort.** 1 h. **Implement in this run: no.** Owner picks the destination.

### I-13 Tidy the remote: delete four merged branches, prune the stale worktree

- All four remote feature branches are merged (0 ahead). `git worktree prune` would drop the dead scratchpad entry. Both are push or local-state operations on the owner's checkout.
- **Implement in this run: no.** Owner.

### I-14 Third independent load gate: x-position ref-column count

- `PARKING.md` 2026-10-28 (g3b review): the MW tie and the ref-set check share a tokenizer; an x-position count of the Ref column is independent. Needs the raw PDFs to validate on all 72 editions.
- **Effort.** 3 to 4 h plus a machine with `data/raw`. **Implement in this run: no.** Cannot be validated here.

### I-15 One source of truth for the web tokens

- `site/styles/tokens.css` (`--text #0B1F3A`) is the record's file by test; `house_style.json` (not in this repo) and `paper_style.TOKENS` say `#333333`. Either the record adopts `house_style.json` tokens, or this repo drops the byte-equality test and reads a committed `house_style.json`. Cross-repo; owner.
- **Implement in this run: no.**

### I-16 A "What is scored" paragraph at the top of the README

- The README buries its only scored result (layer 11) under "How much of it can be relied on?". Three sentences near the top naming the benchmark and the next scoring date (the first report after 31 Dec 2026) would answer the desk's question 3 at a glance. The README's voice is the owner's.
- **Effort.** 0.5 h. **Implement in this run: no.** Owner's prose; noted in PARKING.

## 3. Order for the implementer

1. **I-01** look test (green `pnpm test` first, so every later run of `ops/check.sh` is meaningful).
2. **I-06** stale text (small; do it before I-02 to I-04 so their README/docs pointers land in the right paragraphs).
3. **I-02** fixture-backed figure tests (then the chart lint runs on every later step).
4. **I-03** `RIGHTS.md` + `tests/test_rights.py`.
5. **I-04** `RISK.md` + its source-id test.
6. **I-05** vocabulary canary and alias.

After each step: `env -u VIRTUAL_ENV uv run pytest -q && env -u VIRTUAL_ENV uv run ruff check`, and `cd site && pnpm test && pnpm exec tsc --noEmit`. Never `uv run --active`. Expected end state: `613 passed, 27 skipped` plus the new tests from I-03, I-04 and I-05 (3 + 1 + 5 = 9, so about `622 passed, 27 skipped`), ruff clean, `27 passed` in the site. Commit per item with the owner's identity; do not push.

## Round 2 (26 Nov 2026)

Read in the same worktree on `improve/run-01` at `dc57d0f` (round 1's 13 commits, unpushed). Checks run here: `env -u VIRTUAL_ENV uv run pytest -q -rs` -> `625 passed, 27 skipped`; `env -u VIRTUAL_ENV uv run ruff check` -> clean. Every bug below was reproduced on an in-memory store with the repo's own helpers (scripts kept outside the repo; nothing in the tree was changed but this file).

### (a) Re-triage of round 1's "no" items

None of I-01 to I-06 is partial; all are done.

- **I-07** (layer 12, four unpushed commits): still the owner's call. Decide whether to push a `layer-12-conversion` branch and open a PR, or drop it. Since a54c504 (I-01) now does what `8a16f3d` did, leave `8a16f3d` off that branch.
- **I-08** (capacity years): **yes for nameplate only.** Build `capacity_years.py` and an optional report field to round 1's spec and synthetic acceptance test, leaving out the de-rated columns (`derating.csv` is class d, `semo.iaip`) and the README chart. The chart needs a real report: the fixture lacks the field, and the fixture must not be edited by hand. The de-rated columns wait for the owner's SEM-O rights call.
- **I-09** (a frozen call of our own): still the owner's call. Decide whether the README's "makes no forecasts" stance changes. I-19 below freezes the operators' forecasts, not ours, and does not need that decision.
- **I-10** (SEM-O auction results ledger): still the owner's call. Read sem-o.com's terms and record a class for the final auction results in `RIGHTS.md`. `semo.iaip` is class d today.
- **I-11** (vintage hardening): **(a) and (b) are doable without the owner (yes, about 2.5 h, low value, after I-17 to I-26).** For (a), add a nullable `publication.response_headers` and `fetch.Download.headers`. For (b), flag a re-upload at read time (archived, more than 365 days after the as-of) rather than adding a `published_at_basis` value, which would mean rebuilding the column's check constraint. (c) stays with the owner: the correction semantics of `publication_withdrawn`.
- **I-12** (backup): **yes for the script.** `ops/backup.sh` runs `store.snapshot` and then rsyncs `data/raw`, the newest snapshot and `data/reports` to `$IEGRID_BACKUP_DIR` from `.env`. It exits 2 with a message when the variable is unset; no default. It is run by hand. The owner picks the destination and runs it.
- **I-13** (remote tidy): still the owner's call. Deleting four merged remote branches is a push, and `git worktree prune` runs in the main checkout.
- **I-14** (x-position ref gate): still blocked. It needs the 72 raw editions. The owner either runs it on the machine with `data/raw` or says a session may read the main checkout's `data/raw` read-only.
- **I-15** (web tokens): still the owner's call. Decide which repo yields: the record's `tokens.css` (`--text #0B1F3A`) or `house_style.json` (`#333333`).
- **I-16** ("What is scored" paragraph): still the owner's prose. I-19 gives it the date it needs; the owner writes or approves the three sentences.

### (b) New items, ranked by value

### I-17 Layer 11 marks a year "scored" on the wrong list's date

- **Why.** `plan_score.build` takes `newest = max(as_of)` over both `eirgrid.tso_contracted_nonwind` and `esb.dso_energised_nonrenewable`, counting editions that never parsed too (`plan_score.py:95-97`). It then passes that date to `score`, which sets `scored = newest > 31 Dec` and runs the years to `newest.year` (`plan_score.py:73-74,86`). But observed reads only ESB's energised list (`ids = metrics._latest(con, (DSO_LIST,))`, `:94`, rows at `:100-104`) plus the hand-entered operational rows. The EirGrid list adds nothing to observed and only moves the trigger. EirGrid posts about 5 days after its as-of and ESB about 28, quarterly (README, freshness), so in January 2027 the first EirGrid list past year end will mark 2026 **scored** while observed still comes from ESB's 1 Oct 2026 list. Any distribution gas energised in Oct to Dec 2026 would then be missing from the one scored number the repo publishes (layer 11 README: "This scores itself"; `readme_charts.score` draws the newest scored year). Reproduced: TSO non-wind as of 2027-01-05, ESB energised non-renewable as of 2026-10-01 with Ballymakaily 115.2 MW -> `[(2024, True, 192.0), (2025, True, 307.2), (2026, True, 307.2), (2027, False, 307.2)]`.
- **Exact change.** In `plan_score.build`, read the as-of of the publication `ids[0]` itself: `dso_as_of = con.execute("select as_of from publication where publication_id = ?", [ids[0]]).fetchone()[0]`. Pass it to `score(rows, dso, dso_as_of)` and return `"as_of": str(dso_as_of)` (the "lists to" date in the score caption and on the page). Keep `tso_as_of`, but take it from `metrics._latest(con, (TSO_LIST,))` (parsed editions only). Remove the `newest` query. In `docs/layers/11-plan-score/README.md`, change "the first report after the lists pass 31 Dec 2026" to "the first report after ESB's energised non-renewable list passes 31 Dec 2026"; the module docstring (`:17`) gets the same edit.
- **Acceptance.** In `tests/test_plan_score.py`, an in-memory store built with `tests/test_derating.pub` plus an `as_of` argument (or an `update publication set as_of`). (1) TSO non-wind parsed as of 2027-01-05; DSO energised non-renewable parsed as of 2026-10-01 with one row `OCGT 115.2` energised 2025-03-31. Then `build(con)` gives years `[2024, 2025, 2026]`, 2026 has `scored is False`, `observed_mw == 307.2` (192 + 115.2), and `as_of == "2026-10-01"`. (2) Add a DSO energised non-renewable edition as of 2027-01-01 with the same row: 2026 `scored is True` and a 2027 row appears with `scored is False`. (3) A newer DSO edition with no `parse_result` (refused) changes nothing in (1). The existing `score()` tests pass unchanged, and so do the fixture (its DSO list is 2026-07-01, so 2024 and 2025 stay scored) and the site tests.
- **Risk.** The "lists to" date on the score chart moves from the EirGrid date to the ESB date. That date is the true one, since only ESB's list dates arrivals. No published number changes before January 2027. **Do it before the first weekly run of 2027.**
- **Implement in this run: yes.**
- **Status:** done in 4d95712. Problem confirmed (the old query took max(as_of) over both lists, parsed or not). `pytest -q -p no:warnings` -> 628 passed, 27 skipped; `ruff check` clean. Three new tests (EirGrid-only past 31 Dec stays open at 307.2 MW, ESB as of 2027-01-01 scores 2026 and opens 2027, a refused newer edition of either list moves nothing). Site untouched, so site tests not rerun.

### I-18 A refused newest edition silently drops a whole list from the headline, the county chart, the map and the canary

- **Why.** `store.LATEST_LIVE` (`store.py:286-289`) picks the newest live publication per source whether or not it parsed. `exhibits.technology_groups` (`exhibits.py:153-172`) joins on it and feeds `report._by_technology` (`report.py:228-238`), which gives the README's first finding ("16.57 GW is waiting") and the technology chart. `counties.latest_contracted` (`counties.py:175-181`), `grid.placements` (`grid.py:299-306`) and `vocab.unknown_labels` (`vocab.py:39-46`) use it too. A week whose newest edition fails the load gate is only `attention` (`weekly.py:86`; RISK.md says the gate catches it), and the report is still written. In that week the list contributes no rows. Meanwhile `report._queue` (`report.py:75-96`), derating, delivery and plan_score use `metrics._latest`, which requires a `parse_result`, so the same report disagrees with itself. Reproduced: wind as of 2026-08-05 (Wind 100), non-wind as of 2026-05-01 (Solar 500, Hydrogen 50) and a newer non-wind as of 2026-08-05 that is refused. `_queue` -> `transmission_gw 0.65`; `technology_groups` -> `{'Wind': [100, 0]}` (0.10 GW); `unknown_labels` -> `[]` (the canary misses Hydrogen). Second fault in the same function: `as_of[transmission] = d` (`exhibits.py:170`) keeps whichever row the unordered query returns last. When the wind and non-wind lists carry different dates, the caption's "transmission list as of" is arbitrary.
- **Exact change.** Make `LATEST_LIVE` the newest live edition **that parsed at the current parser version**: `select p.source_id, arg_max(p.publication_id, (p.as_of, p.published_at)) as publication_id from publication p join parse_result r on r.publication_id = p.publication_id and r.parser_version = {int(parse.PARSER_VERSION)} where p.fetched_from is null group by p.source_id`. It becomes an f-string, built lazily or with `parse` imported in `store`; check for an import cycle and use a function `store.latest_live_sql()` if there is one. Update the comment at `store.py:284-285`. In `technology_groups`, keep the oldest as-of per side, the same rule `report._caveats` uses (`report.py:201-202`): `as_of[transmission] = d if as_of[transmission] is None else min(as_of[transmission], d)`. Leave the `status = 'Contracted'` filter (`exhibits.py:161`) alone, but say in its docstring that ESB "On Hold" rows are left out of the headline and counted in `_queue`. That is why the two totals can differ by the On Hold MW (1 MW in the fixture: 1.963 vs 1.964 GW distribution).
- **Acceptance.** A new `tests/test_latest.py`, using the store above. `technology_groups` gives transmission Wind 0.1 + Solar 0.5 + Other 0.05 = 0.65 GW, equal to `_queue()["transmission_gw"]`. `as_of[True] == date(2026, 5, 1)`. `vocab.unknown_labels(con) == [("eirgrid.tso_contracted_nonwind", date(2026, 5, 1), "Hydrogen", 50.0)]`. `counties.latest_contracted(con)` returns the 2026-05-01 rows. With wind as of 2026-08-05 and non-wind as of 2026-05-01, both parsed, `as_of[True] == date(2026, 5, 1)` in either insert order. `tests/test_counties.py::add_contracted` (`:21-30`) inserts project rows with no `parse_result`, so after the change its builds would see no rows. Add the `parse_result` insert there, as `tests/test_vocab.py:13-17` does; that is a fixture fix, not a change of what the test asserts. Then every existing test passes.
- **Risk.** In a normal week nothing changes: the newest live edition is the parsed one. The region build key includes its publications, so a refused week now builds from the previous edition instead of a partial set, which is the intended behaviour.
- **Implement in this run: yes.**
- **Status:** done in 482aad1. Problem confirmed by the new tests failing first (headline 0.10 GW, canary blind to Hydrogen, county build reading the refused edition). `store.LATEST_LIVE` became `store.latest_live_sql()` (no import cycle, but `parse` loads pdfplumber, so it is imported on call); its 6 call sites updated. `pytest -q -p no:warnings` -> 633 passed, 27 skipped; `ruff check` -> All checks passed. Fixture fix only in tests/test_counties.py (parse_result insert). Not run: site tests (site/ untouched).

### I-19 Freeze layer 11's end-2026 scorecard before 31 Dec 2026

- **Why.** Layer 11 is the repo's only scored piece and answers desk question 3. Its next test closes on 31 Dec 2026, and the README says it "scores itself". Nothing records what will be scored before the result exists: the 2026 expectations are recomputed from `plan_editions.csv` on every run, and that CSV is hand-edited for each new edition (PARKING 2026-10-30). Starter section 6: "A forecast is hashed and committed before the number it predicts is published. Pass criteria are written down before the results are seen." Layer 12's `PREREG.md` + `.sha256` is the house pattern (I-07). Freezing these numbers is not a forecast of ours, so I-09's stance question does not arise.
- **Exact change.** After I-17 and I-21, write `docs/layers/11-plan-score/SCORING-2026.md` (one page). It covers:
  - **The target:** new conventional plant in Ireland, rated MW, cumulative from 1 Jan 2024 to 31 Dec 2026.
  - **The editions in sample** (`editions_for(ROWS, 2026)`): GCS 2022, GCS 2023, AIRAA 2025, AIRAA 2026.
  - **Each edition's frozen expected and naive values:** GCS 2022 1,100 and none; GCS 2023 820 and 1,630; AIRAA 2025 820 and 1,100; AIRAA 2026 802 and 1,092. AIRAA 2026's alternative base is also stated, 917.2 if Ballymakaily is also outside it (610 + 192 + 115.2), with 802 named the primary reading, as the code computes it.
  - **The observed rule as coded:** the operational rows plus gas on the newest parsed ESB energised non-renewable list, with the year scored once that list's as-of passes 31 Dec 2026.
  - **What will be reported:** each edition's error and its naive error, and whether |error| < |naive error|. No significance claim, as the layer README already says.
  - **What happens if the rule changes:** later changes go in `docs/layers/11-plan-score/DEVIATIONS.md`.

  Write `SCORING-2026.md.sha256` (`shasum -a 256`). Add a test to `tests/test_plan_score.py` that (1) recomputes the four expected and three naive values from `plan_score.load()` and asserts they equal the numbers in the file, and (2) checks the `.sha256`. Commit locally before 2027-01-01. The push, which makes the timestamp public, and any OpenTimestamps proof are the owner's.
- **Acceptance.** Hand values, from `plan_score.cumulative`: GCS 2022: 120 + 190 + 790 = 1,100. GCS 2023: 330 + 200 + 290 = 820, naive 230 + 1,280 + 120 = 1,630. AIRAA 2025: 530 + 290 = 820, naive 980 + 120 = 1,100. AIRAA 2026: 610 + 192 = 802, naive 900 + 192 = 1,092. Still needed at observed 307.2: 792.8, 512.8, 512.8 and 494.8. Run here: `score(ROWS, DSO, date(2026, 10, 1))` prints exactly these. The test passes; changing any 2024 to 2026 `mw` in `plan_editions.csv` fails it. At the time of writing the CSV's sha256 is `434f4ebd9ec236be93762c317c0ba390f28c114d6ee0bfac26b77c312b5b9b72`; record it in the file.
- **Risk.** An unpushed local commit proves little about timing. The owner's push before 31 Dec is what makes the freeze count. If the owner adds a new AIRAA edition to the CSV before then, its freeze (2026) is not before 2026, so `editions_for` leaves it out and the frozen set still holds.
- **Implement in this run: yes** (the freeze is local; the push is the owner's).
- **Status:** done in cf7d9e6, committed locally on 2026-11-26, before 2027-01-01. SCORING-2026.md holds the four expected values (1,100; 820; 820; 802), the three naive values (1,630; 1,100; 1,092), the 917.2 alternative base, the observed rule as coded and the still-needed MW (792.8, 512.8, 512.8, 494.8). Hand values matched `plan_score` exactly. `SCORING-2026.md.sha256` is `49a0d86f...` for the file; the CSV's sha256 (`434f4ebd...`) is recorded inside it, not asserted by a test, so a new edition row does not break the freeze. Three tests added; changing a 2026 expected MW in the CSV fails them (checked by hand and restored). `pytest -q -p no:warnings` -> 641 passed, 27 skipped; `ruff check` -> All checks passed. The owner pushes; no OpenTimestamps proof made.

### I-20 The distribution delivery pace double-counts a re-issued ESB edition

- **Why.** `delivery.dso_by_edition` (`delivery.py:60-73`) sums every parsed publication of the two energised lists grouped by `as_of`. When a list is re-issued with new bytes under the same as-of (a new publication row, since uniqueness is on `source_id, sha256`, `store.py:41`), both copies are summed. `flows.editions` (`flows.py:55-63`), `report._dso_energised_since` (`report.py:104-108`) and `exhibits.queue_series` (`:243`) all pick one file per date with `arg_max(publication_id, published_at)`; this query does not. Re-issues exist: `checks.same_as_of_pairs` (`checks.py:320-326`) and notebook 15 list them. `delivery.build` then divides the queue by `eds[newest]` (`:316-319`), so a doubled newest edition halves the README's "18.3 years". `legacy_by_edition` (`:76-93`) has the same fault. Reproduced: two parsed `esb.dso_energised_renewable` publications as of 2026-10-01 (published 10-29 and 11-05), each with Solar 10 MW energised 2025-03-01 -> `{2026-10-01: {2025: (20.0, 2)}}`.
- **Exact change.** In both functions, first pick one publication per `(source_id, as_of)` with `arg_max(p.publication_id, p.published_at)`, joined to `parse_result` at `PARSER_VERSION` for `dso_by_edition`, as `flows.editions` does. Then sum the picked publications' rows by `(as_of, year)`. Legacy rows have no `parse_result`, so pick over `publication` only. Add a docstring line that a re-issue replaces, never adds.
- **Acceptance.** A new `tests/test_delivery.py::test_a_reissued_edition_replaces_the_first_copy`, using the store above. `dso_by_edition(con) == {date(2026, 10, 1): {2025: (10.0, 1)}}`. With the later copy's row at 12 MW instead, `(12.0, 1)`: the later file wins. Add an `esb.dso_energised_nonrenewable` edition of the same date with 5 MW in 2025 and the result is `(17.0, 2)`, since the two lists still add. A legacy twin of the test gives the same answers through `esb_legacy_row`.
- **Risk.** If the store holds re-issued energised editions, the pace and stability numbers move on the owner's next report, and the README's "18.3 years" and "7.2" must be regenerated from it. That is a correction of an unfrozen number, and the implementer cannot see its size without the store.
- **Implement in this run: yes.**
- **Status:** done in 8ea6636. Problem confirmed (4 new tests failed first, the doubled edition summed to 20.0 MW and 2 projects). Both `dso_by_edition` and `legacy_by_edition` now pick one file per list and as-of with `arg_max(publication_id, published_at)` (the first over parsed files at PARSER_VERSION, as `flows.editions`; the legacy one over `publication` only). `pytest -q -p no:warnings` -> 645 passed, 27 skipped; `ruff check` -> All checks passed. Not run: site tests (site/ untouched). Owner: if the store holds re-issued energised editions, regenerate the report; the README's 18.3 years and 7.2 may move, and that is a correction of an unfrozen number whose size this run cannot see without the store.

### I-21 Layer 11's "arrived" reads a fixed gas word list with no canary

- **Why.** Observed counts ESB energised rows only when `technology in ("Rice", "RICE", "Nat. Gas", "Gas", "OCGT", "CCGT")` (`plan_score.py:32,103`), matched on the raw word with no `vocab.canon`. The queue's own grouping puts `"Gas Fired Reciprocating Engines"`, `"Diesel"`, `"HVO"` and `"CHP"` in "Gas and oil" (`exhibits.py:46-47`), and a gas reciprocating engine is exactly what "RICE" means. The I-05 canary covers contracted lists only (`vocab.py:41-46`; RISK.md says so), so it never sees the energised list. Failing input: an ESB energised non-renewable row labelled `Gas Fired Reciprocating Engines`, 50 MW, energised 2025-06-01, does not change `observed_mw` for 2025 (stays 307.2) and nothing anywhere says so.
- **Exact change.** In `plan_score`, add `NOT_CONVENTIONAL = frozenset({"Battery", "Battery Storage", "Solar", "Wind", "Hydro", "Biomass", "Biogas", "Biogas + AD", "LFG", "Wave", "Synchronous Condenser"})`. Match on `vocab.canon(technology)`: filter in Python after the query rather than in SQL. Add `unclassified(con) -> list[tuple[str, float, int]]`: (word, MW, rows) on the newest parsed ESB energised non-renewable edition, energised on or after 2024-01-01, where the word is in neither `GAS` nor `NOT_CONVENTIONAL`. Return it in the report section as `"unclassified"`. Call it in `weekly.steps` next to the I-05 canary, flagged `"layer 11 technology word"` and `attention`. Do **not** move any ambiguous word (`Gas Fired Reciprocating Engines`, `CHP`, `Diesel`, `HVO`) into `GAS`. Which of them counts as new conventional plant is a reading of the AIRAA's definition, so the canary surfaces them and the owner decides. Note it in `PARKING.md`.
- **Acceptance.** Rows on one energised edition: OCGT 115.2 (2025-03-31), Battery 20 (2025-05-01), `Gas Fired Reciprocating Engines` 50 (2025-06-01), Diesel 10 (2023-06-01, before the start). `unclassified(con) == [("Gas Fired Reciprocating Engines", 50.0, 1)]`, and 2025 `observed_mw == 307.2` (192 + 115.2, unchanged). A row `Nat.  Gas` with a doubled space counts as gas through `canon`. In `tests/test_weekly.py`, with `plan_score.unclassified` stubbed to one hit, the run is `attention` and `run.problems` contains `Gas Fired Reciprocating Engines`; with it stubbed to `[]`, the quiet week stays `ok`.
- **Risk.** The first real run may go `attention` once for words already on the list. That is intended: those words are exactly the unknown that sets observed's floor.
- **Implement in this run: yes.**
- **Status:** done in 9f61d79. Problem confirmed (new tests failed first: the engine row was in no list and nothing said so). `plan_score.NOT_CONVENTIONAL`, `unclassified(con)` and the report field `unclassified` added; the observed filter now runs in Python over `vocab.canon`; `weekly.steps` flags `layer 11 technology word` as attention. No ambiguous word moved into GAS; PARKING.md records the owner's reading to settle. `pytest -q -p no:warnings` -> 638 passed, 27 skipped; `ruff check` -> All checks passed. The test_weekly fixture stubs `plan_score.unclassified` by default. Site untouched.

### I-22 No alarm when a publisher stops updating a list but leaves the old PDF up

- **Why.** A list that is still linked but no longer updated looks healthy every week: the same sha256 is "unchanged" (`ingest.py:68-69`) and `missing_sources` stays empty (`ingest.py:116`). RISK.md has no row for it. It has happened here before: EirGrid's TSO connected list stopped at Oct 2022 (PARKING 2026-10-28). A desk needs to know when its number is overdue as much as what it says.
- **Exact change.** Add `checks.overdue_lists(con, today: date) -> list[tuple[str, date, int, int]]`, giving (source_id, newest as-of, age in days, median gap in days). Run it over the 8 `sources.SOURCES` ids, using the distinct as-of dates of each source's publications (live or archived). It skips a source with fewer than 4 dates. The median is taken over the gaps between the last 6 dates, and a list is flagged when age > `OVERDUE_FACTOR` (1.5) x median. In `weekly.steps`, flag each hit as `overdue list: <source_id> newest <as_of>, <age> days old, editions about every <gap> days`, status `attention`. Add a RISK.md row ("A publisher stops updating a list but leaves the file up") pointing to it.
- **Acceptance.** As-of dates 2026-01-01, 04-01, 07-01, 10-01 give gaps of 90, 91 and 92, median 91, threshold 136.5. With `today = date(2027, 2, 15)` the age is 137 and the result is `[(sid, date(2026, 10, 1), 137, 91)]`. With `date(2027, 2, 13)` the age is 135 and the result is `[]`. Three dates give `[]`. A weekly test with the check stubbed gives `attention` and the note text. `test_docs.py` still passes.
- **Risk.** EirGrid's cadence is irregular (the fixture's last two non-wind editions are 2025-09-17 and 2026-08-05), so the first runs may flag a list that is merely slow. It is attention, not failure, and the factor is one constant.
- **Implement in this run: yes.**
- **Status:** done in 8494703. Problem confirmed (nothing in ingest or the weekly run looks at age). `checks.overdue_lists(con, today)` added with `OVERDUE_FACTOR = 1.5`; hand values from the item hold (gaps 90, 91, 92, median 91, 137 days flagged, 135 not, three dates skipped). `weekly.steps` flags `overdue list: ...` as attention; RISK.md has the new row. `pytest -q -p no:warnings` -> 650 passed, 27 skipped; `ruff check` -> All checks passed. The first real run may flag a slow EirGrid list; that is attention, not failure.

### I-23 Public text out of step with the rights register

- **Why.**
  - `NOTICE` (tracked, public) names EirGrid, ESB, OSM and IEA Wind and "other sources cited in resolutions.csv" (`NOTICE:9-11`). It says nothing of the SEM-O packs (`derating.csv`), the EirGrid/SONI AIRAA and GCS tables (`adequacy.csv`, `plan_editions.csv`), or the quotes in `cited_counties.csv` and `cited_stations.csv`. All of these are class d in `RIGHTS.md`.
  - `docs/README.md:15` tells the reader to export `docs/img` for an arXiv source tree. Starter section 6 says "the arXiv paper export takes public-domain figures only", and no figure here is public domain: every one draws on the EirGrid/ESB lists, whose permission scope is unrecorded. `/paper/` is also not git-ignored, so an export could be committed.
  - `report.py:213-214` prints "Not for publication: ESB Networks' terms forbid republishing its lists without written permission" on the page and in the committed fixture, while `README.md:167` says both publishers confirmed permission.
- **Exact change.**
  - In `NOTICE`, add one line per tracked data file not yet named (`derating.csv`: SEM-O Initial Auction Information Packs; `adequacy.csv`, `plan_editions.csv`: EirGrid and SONI adequacy assessments and capacity statements; `cited_counties.csv`, `cited_stations.csv`: short quotations with URLs). Add one closing line: "Licence classes and the terms as read are in RIGHTS.md; several of these sources' terms are not yet confirmed."
  - In `docs/README.md:15`, after the export command, add: "None of this repository's figures is public-domain, so none goes into an arXiv export until the owner records the publishers' permission scope (RIGHTS.md)."
  - Add `/paper/` to `.gitignore`, anchored. Leave `ops/export_paper_figures.py` unchanged: it is vendored byte for byte (`pyproject.toml:31-39`).
  - Leave the `report.py` caveat as it is. Its wording depends on the permission text the owner is to paste (PARKING 2026-11-21), so it is the owner's.
- **Acceptance.** `grep -c "RIGHTS.md" NOTICE` gives 1. Every file named in `RIGHTS.md`'s class d rows that sits under `src/iegrid/data/` is also named in `NOTICE`; add this as a test in `tests/test_rights.py`, hand count 7 files: `derating.csv`, `adequacy.csv`, `plan_editions.csv`, `external_checks.csv`, `resolutions.csv`, `cited_counties.csv`, `cited_stations.csv`. `git check-ignore -q paper/_export/x` exits 0. pytest passes.
- **Risk.** None to numbers. It makes the open rights question more visible in a second public file, which is honest.
- **Implement in this run: yes** for NOTICE, docs and `.gitignore`. **No** for the report caveat: the owner chooses its wording with the permission text.
- **Status:** done in 0f9976e (NOTICE, docs/README.md, .gitignore only; the report.py caveat left alone, as the item says). Hand count confirmed: 7 class d files under src/iegrid/data/ in RIGHTS.md's where-it-appears column, all now named in NOTICE; `grep -c RIGHTS.md NOTICE` -> 1; `git check-ignore -q paper/_export/x` exits 0. Two tests added to tests/test_rights.py (the .gitignore test reads the file rather than calling git, so it also works outside a clone). `pytest -q -p no:warnings` -> 654 passed, 27 skipped; `ruff check` -> All checks passed. Owner: the report.py caveat and the README's permission sentence still disagree until you paste the permission text (PARKING 2026-11-21).

### I-24 Seven of the sixteen README charts draw on class d sources: register them and stop an eighth

- **Why.** Starter 7.2 rule 10: "class D charts only under `.local/`". `docs/img` is public, and the following charts read class d inputs:
  - `firm` reads `derating.csv` (`semo.iaip`).
  - `plan` and `score` read `adequacy.csv` and `plan_editions.csv` (`eirgrid.airaa`).
  - `external` reads `external_checks.csv` (`iea.wind`).
  - `left` reads `resolutions.csv` (news and archaeology quotes; `connected` takes `resolutions` outcomes).
  - `counties` and `map` read `cited_counties.csv` and `cited_stations.csv` (`region.py`, `grid.py`).

  `RIGHTS.md` lists some of these under "where it appears" but names no chart set, and no test would notice a new chart drawn from class d data. Moving or keeping them is the owner's open decision (PARKING 2026-11-21).
- **Exact change.** Add a second table to `RIGHTS.md`, "Charts and the sources they draw on": `chart | report fields | source_ids`, one row per `readme_charts.CHARTS` entry, derived by reading each chart function's `rep[...]` keys and the module that builds each field. Add a sentence to the bold paragraph naming the class d chart set. Add `tests/test_rights.py::test_every_chart_has_a_sources_row_and_the_class_d_set_is_the_one_named`. The test checks three things. First, the table's chart set equals `set(readme_charts.CHARTS)`. Second, every source_id in it exists in the main table. Third, the charts with any class d source equal the set named in the paragraph, so adding an eighth means editing the register in the open.
- **Acceptance.** With today's code the class d set is `{"firm", "plan", "score", "external", "left", "counties", "map"}`: 7 of 16, checked against `src/iegrid/*.py` reads of the seven class d CSVs. Removing the `firm` row fails the first check, and adding a new chart to `CHARTS` without a row fails it too.
- **Risk.** It puts a count of rule-breaking public charts into a public file. That is the truth until the owner chooses.
- **Implement in this run: yes** for the register and the ratchet. **No** for moving any chart to `.local/`, which is the owner's per-source call, already parked.
- **Status:** done in 7c0ec81 (register and ratchet only; no chart or data file was moved, as the item says). RIGHTS.md gains the table "Charts and the sources they draw on" (16 rows, derived from each chart's `rep[...]` keys and the builder modules) and one sentence naming the class d set, 7 of 16: counties, external, firm, left, map, plan, score. Check against the code: `firm` reads derating.csv, `plan` and `score` adequacy.csv and plan_editions.csv, `external` external_checks.csv, `left` resolutions.csv, `counties` and `map` cited_counties.csv and cited_stations.csv. `ia.wayback` is treated as a fetch channel (its own row says no content of its own is published), so `history` is not counted as class d on its account; if the owner reads it otherwise, add the row and the name to the sentence and the test says so. `parse_register` now stops at the first line that is not part of its table. The new test fails if the firm row is removed or a class d source is added to a chart row (both checked, restored). `pytest -q -p no:warnings` -> 655 passed, 27 skipped; `ruff check` -> All checks passed.

### I-25 Lock each README caption to its committed `.tex` caption

- **Why.** RISK.md: "README prose is not covered" by any test. Every README figure line repeats the finding and source of `docs/img/<name>.tex` by hand. All 16 pairs match today (checked here by script). A chart regenerated without a README edit, or the reverse, would ship two different headline numbers ("16.57 GW") in one public file, and `tests/test_readme_charts.py` checks only that images exist and credits are present.
- **Exact change.** In `tests/test_readme_charts.py`, for each `![...](docs/img/<name>.png)` followed by `*Figure: ...*` in `README.md`, and for each `![...](../../img/<name>.png)` caption in `docs/layers/*/README.md`, unescape the `.tex` caption (`\%` -> `%`, `\textcopyright{}` -> `©`). Then assert two things: the README finding (text before `" Source:"`) starts with the `.tex` caption's first sentence (up to the first `". "`), and the README's source text equals the `.tex` `Source:` text up to its final period.
- **Acceptance.** Passes on the committed files: 16 of 16 in `README.md`, plus the layer READMEs that embed a chart. Changing `16.57` to `16.58` in `README.md:32` fails, naming `technology`.
- **Risk.** A deliberate wording difference between README and caption would need the caption changed in the chart code. That is intended: the chart code is where findings are computed.
- **Implement in this run: yes.**
- **Status:** done in fb7a3e9. 16 of 16 captions in README.md match their .tex finding and source, plus the three layer READMEs that embed a chart (firm, plan, score). The only normalisation beyond the item's two is LaTeX `--` to an en dash (pace-dso and pace-tso print "2023--2025" in the .tex). Changing `16.57` to `16.58` in README.md fails, naming `technology` (checked and restored). `pytest -q -p no:warnings` -> 652 passed, 27 skipped; `ruff check` -> All checks passed. RISK.md's README row updated.

### I-26 The burn-down's "share at three years" leaves undated energisations out with no bound

- **Why.** `metrics.burndown` counts every energised row in `energised_mw` and in `share`, but only rows with an `energised_on` in `energised_at` (`metrics.py:186-189`). `share_at` sums `energised_at` only (`:148-153`). So an ECP project ESB lists as energised with "Date unavailable at this time" (the 2024-2025 lists, PARKING 2026-10-28) never counts at any age, and the README's "9.5% ... no later batch has passed 1.1%" (README:56) is a floor that nobody has labelled one. Failing input: `Burndown(..., energised_mw=30, contracted_mw=70, energised_at=((10, 10),), age_months=92)` gives `share == 0.3` but `share_at(92) == 0.1`, at the batch's full age.
- **Exact change.** Add `undated_mw: Decimal` to `Burndown`: energised rows with `energised_on is None`. Add `share_at_high(months)`, which is `(dated by then + undated) / total` and None under the same rule as `share_at`. Add `undated_mw` and `share_at_high` to each `report._stuck` burndown entry. On the page, the burn-down note says "plus up to X MW energised on an unknown date" when `undated_mw > 0`. `share_at` and the README sentence are left unchanged until the owner's next report shows whether any batch has undated MW.
- **Acceptance.** For the input above with `undated_mw=20`: `share_at(36) == 0.1` and `share_at_high(36) == 0.3`. With `undated_mw=0` the two are equal. `test_share_at_compares_batches_at_the_same_age` still passes. The report and site tests pass, since the new fields are optional and the page note renders only when the field is above 0. Check that `checks.numbers_not_from_report` still passes.
- **Risk.** None to published numbers until the owner regenerates. Then the README sentence may need "at least".
- **Implement in this run: yes.**
- **Status:** done in 7d1a017. Problem confirmed by reading `metrics.burndown` (undated energised rows added to `energised_mw` but to no `energised_at` bucket) and by the hand case: with `undated_mw=20`, `share_at(36) == 0.1` and `share_at_high(36) == 0.3`; with 0 they are equal. `Burndown.undated_mw` (default 0, so existing constructions work), `share_at_high`, `_stuck` entries gain `undated_mw` and `share_at_high`, and the page prints "<batch> plus up to X MW energised on an unknown date" only when X > 0. `share_at` and the README sentence unchanged. `checks.numbers_not_from_report` passes with and without the note (tested). `pytest -q -p no:warnings` -> 658 passed, 27 skipped; `ruff check` -> All checks passed. The site was not touched (its types ignore the two extra fields). Owner: whether any batch has undated MW is only visible on the next regenerated report; if so, the README's "9.5% ... no later batch has passed 1.1%" may need "at least".

### Order for the implementer (round 2)

1. **I-17** layer 11 trigger. Do it first; it must be in before January 2027.
2. **I-18** latest parsed edition.
3. **I-21** layer 11 word canary.
4. **I-19** freeze (needs I-17 and I-21 settled, and must be committed before 2027-01-01).
5. **I-20** re-issue double count.
6. **I-22** overdue lists.
7. **I-25** caption lock.
8. **I-23** public text.
9. **I-24** chart register.
10. **I-26** burn-down bound.
11. Then the re-triaged I-08 (nameplate), I-12 (script) and I-11 (a)+(b), if time allows.

After each item, run `env -u VIRTUAL_ENV uv run pytest -q && env -u VIRTUAL_ENV uv run ruff check`, then `cd site && pnpm test && pnpm exec tsc --noEmit`. Commit per item with the owner's identity; do not push. Expected end state: 625 passed plus the new tests, 27 skipped, ruff clean, site 30 passed.
