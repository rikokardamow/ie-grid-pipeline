# Layer 11: the end-2026 scorecard, frozen

Frozen on 26 November 2026, before 31 December 2026, so before any list can score 2026. This file states what will be scored and how, so that the result cannot move the test. The operators' numbers below are their published expectations, copied from `src/iegrid/data/plan_editions.csv`; none is a forecast of this repository's own. `tests/test_plan_score.py` recomputes every number in the tables from that file and checks this file's hash, so editing either without the other fails the test.

## The target

New conventional plant in Ireland, rated MW, cumulative from 1 Jan 2024 to 31 Dec 2026.

## The editions in sample

An edition is scored on a year only if its data freeze comes before that year starts (`plan_score.editions_for(rows, 2026)`). Four editions qualify, each with the cumulative figure it expected for the end of 2026 and the benchmark reading of the same table (everything awarded in a capacity auction arrives in the year it was awarded for):

| edition | freeze | expected by end 2026 (MW) | naive, everything awarded on time (MW) |
|---|---|---|---|
| GCS 2022 | 2022 | 1,100 | none |
| GCS 2023 | 2023-05 | 820 | 1,630 |
| AIRAA 2025 | 2024-05-08 | 820 | 1,100 |
| AIRAA 2026 | 2025-06-30 | 802 | 1,092 |

Hand working, from `plan_score.cumulative`:

- GCS 2022 prints per-year gas turbine MW: 2024 120, 2025 190, 2026 790. 120 + 190 + 790 = 1,100. It prints no awards, so it has no naive reading.
- GCS 2023 expected 330 + 200 + 290 = 820. Its awards: 230 + 1,280 + 120 = 1,630.
- AIRAA 2025 prints per-year MW: expected 530 (2025) + 290 (2026) = 820. Its awards: 980 + 120 = 1,100.
- AIRAA 2026 prints a cumulative table that leaves out plant already operating, so the 192 MW operating at its freeze is added back: 610 + 192 = 802. Its awards: 900 + 192 = 1,092.

The primary reading of AIRAA 2026 is 802 MW, as the code computes it. Its alternative base is stated here so that it cannot be chosen afterwards: if the Ballymakaily RICE unit (115.2 MW, energised 31 Mar 2025) is also outside the table's base, the figure is 610 + 192 + 115.2 = 917.2 MW. The 802 reading is the one scored; 917.2 is reported beside it, not instead of it.

## What counts as arrived (the observed rule, as coded)

Observed is a floor, summed by year of energisation, up to and including 2026:

1. The operational rows in `plan_editions.csv`: FlexGen Ringsend, Poolbeg and Corduff, 64 MW each, 192 MW, all 2024.
2. Plus gas on the newest parsed ESB energised non-renewable list: rows energised on or after 1 Jan 2024 whose technology word, read through `vocab.canon`, is one of `plan_score.GAS` (Rice, RICE, Nat. Gas, Gas, OCGT, CCGT). Ambiguous words (Gas Fired Reciprocating Engines, CHP, Diesel, HVO) are not counted; the weekly run flags any word that is neither gas nor known not to be conventional (`plan_score.unclassified`), and the owner's reading of them is parked.

At freeze the observed value for 2026 is 307.2 MW (192 + 115.2, the ESB list as of 1 Oct 2026), so the MW each edition still needs is 792.8, 512.8, 512.8 and 494.8.

The year is scored once the as-of date of that ESB list passes 31 Dec 2026. EirGrid's lists do not trigger it. Until then the year stays open.

## What will be reported

For each of the four editions: its error (expected less observed), its naive error (naive less observed, where it has one), and whether the absolute error is smaller than the absolute naive error. Nothing else is claimed. No significance claim is made, as the layer README already says: four editions scored on one year are a record, not a test of skill.

## If the rule changes

Any change to the target, the editions, the expected or naive values, or the observed rule made after this date is written, with its reason, in `docs/layers/11-plan-score/DEVIATIONS.md` and reported beside the result. This file is not edited. A new edition added to `plan_editions.csv` with a freeze in 2026 or later is not scored on 2026, so the four above stand.

## Reference

`plan_editions.csv` as of this freeze: sha256 `434f4ebd9ec236be93762c317c0ba390f28c114d6ee0bfac26b77c312b5b9b72`. This file's own hash is in `SCORING-2026.md.sha256`. Committing locally is not a timestamp anyone else can check: the push, and any independent timestamp, are the owner's.
