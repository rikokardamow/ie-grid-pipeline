"""The newest live edition of each list means the newest one that parsed: a refused edition is not
an empty list, so the headline, the county build and the vocabulary canary all read the one before it."""

from datetime import UTC, date, datetime

import pytest

from iegrid import counties, exhibits, parse, report, store, vocab

NOW = datetime(2026, 8, 20, tzinfo=UTC)
WIND, NONWIND = "eirgrid.tso_contracted_wind", "eirgrid.tso_contracted_nonwind"


def edition(con, source, as_of, sha, rows, parsed=True):
    pid = store.insert(con, store.Publication(
        source, f"u-{sha}", sha, 1, as_of, datetime(as_of.year, as_of.month, as_of.day, tzinfo=UTC),
        "last-modified", "estimated", f"raw/{sha}.pdf", NOW))
    if parsed:
        con.execute("insert into parse_result values (?, ?, 1, 1, 1, 1, now())", [pid, parse.PARSER_VERSION])
    for i, (tech, mw) in enumerate(rows, 1):
        con.execute("insert into project_row values (?, ?, ?, 1, ?, 'n', ?, ?, '', '', '', '', "
                    "'Contracted', null, null, '', '', null)",
                    [pid, parse.PARSER_VERSION, i, f"TG{sha}{i}", tech, mw])
    return pid


@pytest.fixture
def refused(con):
    """Wind as of 5 Aug; non-wind as of 1 May, parsed; a newer non-wind, 5 Aug, refused."""
    edition(con, WIND, date(2026, 8, 5), "w", [("Wind", 100)])
    old = edition(con, NONWIND, date(2026, 5, 1), "n1", [("Solar", 500), ("Hydrogen", 50)])
    new = edition(con, NONWIND, date(2026, 8, 5), "n2", [("Solar", 500)], parsed=False)
    return con, old, new


def test_the_headline_counts_the_list_the_refused_edition_replaces(refused):
    con, _, _ = refused
    _order, groups, as_of = exhibits.technology_groups(con)
    transmission = sum(g[0] for g in groups.values())
    assert float(transmission) == 650.0
    assert float(transmission) / 1000 == report._queue(con)["transmission_gw"] == 0.65
    assert as_of[True] == date(2026, 5, 1)


def test_the_canary_reads_the_same_edition_as_the_headline(refused):
    con, _, _ = refused
    assert vocab.unknown_labels(con) == [(NONWIND, date(2026, 5, 1), "Hydrogen", 50.0)]


def test_the_county_build_reads_the_parsed_edition(refused):
    con, old, new = refused
    pids = {pid for pid, _, _ in counties.latest_contracted(con)}
    assert old in pids and new not in pids


@pytest.mark.parametrize("first", ["wind", "nonwind"])
def test_the_transmission_date_is_the_oldest_of_the_two_lists_in_either_insert_order(con, first):
    adds = {"wind": lambda: edition(con, WIND, date(2026, 8, 5), "w", [("Wind", 100)]),
            "nonwind": lambda: edition(con, NONWIND, date(2026, 5, 1), "n", [("Solar", 500)])}
    adds[first]()
    adds["nonwind" if first == "wind" else "wind"]()
    assert exhibits.technology_groups(con)[2][True] == date(2026, 5, 1)
