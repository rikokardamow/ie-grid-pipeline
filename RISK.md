# RISK.md: what can go wrong

Written 2026-11-21 by improve run-01, from the record (`PARKING.md`, `docs/layers/00-decisions.md`) and the code, not before building (the project is already built). One page. A new row is needed whenever a source or a dependency is added; `tests/test_docs.py` fails if a source id in `src/iegrid/sources.py` is missing from this file.

## Sources the weekly run fetches

`eirgrid.tso_contracted_wind`, `eirgrid.tso_contracted_nonwind`, `esb.dso_contracted_renewable`, `esb.dso_energised_renewable`, `esb.dso_contracted_nonrenewable`, `esb.dso_energised_nonrenewable`, `esb.dso_live_assessments`, `esb.renewable_summary`. All eight are PDF lists on two publisher pages (`EIRGRID_PAGE`, `ESB_PAGE` in `sources.py`).

| risk | how it shows | what catches it today | gap | owner |
|---|---|---|---|---|
| A publisher renames, moves or drops one of the eight lists (any `eirgrid.*` or `esb.*` source id above) | The page scan finds no link for the source | `ingest.Summary.missing_sources` fails the run (exit 1) | none | owner, by hand each week |
| A new kind of list appears on a page | An unknown PDF link | the run is marked `attention` and the link goes to `run_log.problems` (`weekly.py`) | nobody has to act on it; it repeats weekly until `sources.py` is updated | owner |
| A publisher stops updating a list but leaves the file up (EirGrid's TSO connected list stopped at Oct 2022) | The same sha256 is "unchanged" every week and the source is never missing | `checks.overdue_lists` in the weekly run: a source with at least four as-of dates whose newest is older than 1.5 times the median gap of its last six marks the run `attention` (`OVERDUE_FACTOR`) | EirGrid's cadence is irregular, so a slow list can be flagged before it is dead; the factor is one constant | owner |
| A list moves from PDF to XLSX or an HTML table | The source reads as missing | `missing_sources` (so it fails loudly) | the message says "missing", not "changed format" | owner |
| The as-of phrase vanishes or is reworded | No as-of can be read from the PDF text | an ingest error fails the run (`asof.py`) | none | owner |
| The table layout changes | The parsed MW or the ref set stops matching the printed total | the load gate (MW tie, ref set, voltage-line count); the edition is not stored; `load.newest_unparsed` reports a newest edition that does not parse on every run | a gate keyed on text and MW only; the independent x-position count is parked (PARKING 2026-10-28, IMPROVE I-14) | owner |
| A technology or class label is added or respelled | Its MW would fall into "Other" or "left alone" (the gate ties MW, not words) | `vocab.unknown_labels` in the weekly run marks the run `attention` with the word and its MW until it is added to `vocab.KNOWN_EXTRA` or a grouping table; `vocab.canon` reads the one known PDF wrap ("Autoproduce r") as one word | the check covers the latest live contracted editions only | owner |
| `Last-Modified` disappears from a response | `published_at` falls back to ingest time | `published_at_basis` records it and `vintage_quality` is always `estimated` | the headers themselves are not stored (IMPROVE I-11) | owner |
| An Internet Archive re-upload dates a 2008 file 2015 | `published_at` is years after the as-of, under the same `last-modified` label as a live header | notebook 15 lists them (PARKING 2026-10-28) | not flagged in the store or the report | owner |
| A publication is stored with a wrong as-of or date | The record is wrong and cannot be corrected | review before merge; the store was rebuilt once from a backup (PARKING 2026-10-28) | the store is insert-only: no correction path (IMPROVE I-11 part c, an owner design call) | owner |
| The store or the raw PDFs are lost | One machine holds `data/` (git-ignored) | `store.snapshot` copies for notebooks; the Internet Archive holds older editions | no backup of `data/raw`, the store or `data/reports` (IMPROVE I-12); the public repo must not hold the PDFs | owner |
| DuckDB's single-writer lock meets an open notebook | The weekly run cannot open the store | notebooks read snapshots, not the live file | a notebook opened on the live file still blocks the run | owner |
| The record (`energy-forecasting`) changes its shared CSS | The site's look test fails on the owner's machine | `site/tests/look.test.ts`: `tokens.css` byte for byte; `base.css` as a prefix with no token definitions in what the record appends | an edit inside the shared part needs a deliberate copy | owner |
| A number is hard-coded in prose | The page or README disagrees with the report | the site's perturbation test moves every number in the report and fails if a page does not follow | README figure captions are locked to the committed `docs/img/*.tex` captions (`tests/test_readme_charts.py`); other README prose is not covered | owner |
| A publisher withdraws or narrows its permission, or its terms are read differently | A source's class changes | `RIGHTS.md` and `tests/test_rights.py` (every cited host has a row; every class-d row says "owner to read"; every README chart has a row in the charts table, and the charts drawing on a class d source are the set RIGHTS.md names) | the scope and wording of the EirGrid and ESB Networks permissions are not recorded; 15 sources are class d with some data in tracked files (see `RIGHTS.md`, PARKING 2026-11-21) | owner |
| OpenStreetMap services change limits or refuse | Place lookups or grid lines fail | answers cached in `data/osm/` (not in git), one query per name; a failed fetch makes the run `attention` | none | owner |
| `uv run --active` in a worktree | The main checkout's editable install points at the worktree | none in code | convention only: use `env -u VIRTUAL_ENV uv run ...` | owner |

## Per-layer risk files

- `docs/layer-connected-risk.md`: the EirGrid connected lists (written before that layer was built).
- Layer 12 (conversion by technology) has its own `RISK.md` on a branch that is not yet in `origin` (IMPROVE I-07).

## Checks before a merge

`ops/check.sh` runs ruff, pytest, the site tests and the type check, on this machine only: the repository runs no GitHub workflows. In a git worktree use `env -u VIRTUAL_ENV uv run pytest -q && env -u VIRTUAL_ENV uv run ruff check`, then `cd site && pnpm test && pnpm exec tsc --noEmit`. Never `uv run --active`.
