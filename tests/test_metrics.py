from datetime import date

import pytest

from iegrid import metrics, parse, store


@pytest.mark.parametrize("text, batch", [
    ("2020-batch-(ecp-2.1)-results-joint-so-publication-january-2021.pdf", "ECP-2.1"),
    ("2018-batch-(ecp-1)-results-joint-so-publication-nov2018.pdf", "ECP-1"),
    ("2024-batch-ecp-2-5-results-joint-so-publication.pdf", "ECP-2.5"),
    ("sept-2025-batch-ecp-gss-1-results-initial-publication.pdf", "GSS-1"),
    ("ECP-2.2 - Non-Batch", None),   # rolling offers, not the batch's
    ("ECP 2.3", "ECP-2.3"), ("ECP2.3", "ECP-2.3"), ("ECP-2.5.1", "ECP-2.5"),
    ("ECP-1", "ECP-1"),
    ("Gate 3", None),
])
def test_batch_of(text, batch):
    assert metrics.batch_of(text) == batch


@pytest.mark.parametrize("ptype, route", [
    ("ECP-2.3", "ECP-2.3"), ("Gate 3", "Gate 3"), ("post Gate 1", "Gate 1"),
    ("Pre-Gate 1", "Gate 1"), ("Non GPA", "Non GPA"), ("T-4 2027/2028", "T-4 capacity auction"),
    ("T-3 2024/2025", "T-3 capacity auction"), ("T- 2027/28", "capacity auction"),
    ("PCI", "PCI"), ("ECP-2.4 - Non-Batch", "Non-Batch"), ("", "other"),
])
def test_route(ptype, route):
    assert metrics.route(ptype) == route


def test_month_in_a_results_file_name():
    assert metrics._name_month("joint-so-publication_nov2018.pdf") == date(2018, 11, 1)
    assert metrics._name_month("results-joint-so-publication-january-2021.pdf") == date(2021, 1, 1)
    assert metrics._name_month("results-joint-so-publication.pdf") is None
    assert metrics._name_month("cru-decision-2023.pdf") is None   # 'dec' inside a word


def test_share_is_of_projects_still_listed():
    from decimal import Decimal as D
    b = metrics.Burndown("ECP-1", metrics.BatchDate(date(2018, 11, 1), True), D(196), D(244),
                         19, 28, (), 92)
    assert round(b.share, 3) == round(196 / 440, 3)


OLD = """Wexford 110 kV 19 Wexford Synchronous Condenser LCIS 2024 Synchronous Condenser 0.0 Aug 2025
Erkina 110 kV TG433 Erkina Solar Park ECP-2.1 Solar 66.6 Jun 2021
Clahane 110 kV TG275 Banemore Solar Farm Non GPA Solar 34.0 Jun 2018"""


def test_a_misprinted_ref_fails_the_name_check():
    """g5 review: TG619 was printed as '19' in Sep 2025, so its 'join' was a relabel."""
    assert metrics._vanished_namesake("Wexford Synchronous Condenser", "TG619", OLD,
                                      persisting={"TG433"})


def test_a_namesake_still_listed_is_another_project():
    # Erkina 2 joins; Erkina Solar Park (TG433) is in both editions
    assert not metrics._vanished_namesake("Erkina Solar", "TG633", OLD, persisting={"TG433"})


def test_a_genuine_join_passes():
    assert not metrics._vanished_namesake("Culmullin Solar Farm", "TG607", OLD,
                                          persisting={"TG433"})


def test_share_at_compares_batches_at_the_same_age():
    from decimal import Decimal as D
    b = metrics.Burndown("ECP-1", metrics.BatchDate(date(2018, 11, 1), True), D(30), D(70),
                         2, 5, ((10, D(10)), (40, D(20))), 92)
    assert b.share_at(12) == 0.1
    assert b.share_at(48) == 0.3
    assert b.share_at(100) is None   # not that old yet


def test_a_batch_energised_on_an_unknown_date_is_a_bound_not_a_zero():
    """Energised rows ESB lists with no date ("Date unavailable at this time") never count at any age, so
    share_at is a floor; share_at_high adds them, and the two agree when none are undated."""
    from decimal import Decimal as D
    batch = metrics.BatchDate(date(2018, 11, 1), True)
    b = metrics.Burndown("ECP-1", batch, D(50), D(50), 3, 5, ((10, D(10)), (40, D(20))), 92, D(20))
    assert b.share == 0.5
    assert b.share_at(36) == 0.1 and b.share_at_high(36) == 0.3
    assert b.share_at(100) is None and b.share_at_high(100) is None      # not that old yet
    none = metrics.Burndown("ECP-1", batch, D(30), D(70), 2, 5, ((10, D(10)), (40, D(20))), 92)
    assert none.undated_mw == 0 and none.share_at(48) == none.share_at_high(48) == 0.3


def test_burndown_counts_the_energised_mw_with_no_date_apart_from_the_dated(con, monkeypatch):
    from datetime import UTC, datetime
    from decimal import Decimal as D

    monkeypatch.setattr(metrics, "batch_dates", lambda con: {"ECP-1": metrics.BatchDate(date(2018, 11, 1), True)})
    pid = store.insert(con, store.Publication(
        "esb.dso_energised_renewable", "u", "a", 1, date(2026, 10, 1), datetime(2026, 10, 29, tzinfo=UTC),
        "last-modified", "estimated", "raw/a.pdf", datetime(2026, 10, 29, tzinfo=UTC)))
    con.execute("insert into parse_result values (?, ?, 1, 1, 1, 1, now())", [pid, parse.PARSER_VERSION])
    for i, (mw, on) in enumerate([(10, "2020-03-01"), (20, None)], 1):
        con.execute("insert into project_row values (?, ?, ?, 1, ?, 'n', 'Solar', ?, '', '', '', 'ECP-1', "
                    "'Energised', null, ?, '', '', null)", [pid, parse.PARSER_VERSION, i, f"D{i}", mw, on])
    [b] = metrics.burndown(con, date(2026, 10, 1))
    assert (b.energised_mw, b.undated_mw) == (D(30), D(20))
    assert b.energised_at == ((16, D(10)),)
