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
