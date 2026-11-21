"""The vocabulary canary: a technology word the code does not know is reported, not silently
bucketed into "Other"; the one known PDF-wrap alias reads as one word."""

from datetime import UTC, date, datetime

from iegrid import derating, exhibits, parse, store, vocab

NOW = datetime(2026, 11, 21, tzinfo=UTC)
SRC = "eirgrid.tso_contracted_nonwind"
ASOF = date(2026, 8, 5)


def pub(con, source=SRC, sha="a", fetched_from=None):
    pid = store.insert(con, store.Publication(
        source, f"u-{sha}", sha, 1, ASOF, NOW, "last-modified", "estimated",
        f"raw/{sha}.pdf", NOW, fetched_from=fetched_from))
    con.execute("insert into parse_result values (?, ?, 1, 1, 1, 1, now())", [pid, parse.PARSER_VERSION])
    return pid


def add(con, pid, order, tech, mw, name="n"):
    con.execute("insert into project_row values (?, ?, ?, 1, ?, ?, ?, ?, '', '', '', '', '', null, null, '', '', null)",
                [pid, parse.PARSER_VERSION, order, f"TG{order}", name, tech, mw])


def test_a_word_nobody_knows_is_listed_with_its_mw():
    con = store.connect(":memory:")
    pid = pub(con)
    for i, (tech, mw) in enumerate([("Wind", 100.0), ("Solar", 50.0), ("Hydrogen", 50.0)], 1):
        add(con, pid, i, tech, mw)
    assert vocab.unknown_labels(con) == [(SRC, ASOF, "Hydrogen", 50.0)]


def test_the_wrapped_word_is_the_known_alias_and_still_groups_as_other():
    con = store.connect(":memory:")
    pid = pub(con)
    for i, (tech, mw) in enumerate([("Wind", 100.0), ("Solar", 50.0), ("Autoproduce r", 50.0)], 1):
        add(con, pid, i, tech, mw)
    assert vocab.unknown_labels(con) == []
    assert vocab.canon("Autoproduce r") == "Autoproducer"
    assert vocab.canon("  Wind  +   Battery ") == "Wind + Battery"
    assert exhibits.group("Autoproduce r") == "Other"


def test_only_live_editions_are_checked():
    con = store.connect(":memory:")
    pid = pub(con, fetched_from="https://web.archive.org/web/2012/x")
    add(con, pid, 1, "Hydrogen", 50.0)
    assert vocab.unknown_labels(con) == []


def test_only_the_newest_live_edition_of_a_list_is_checked_and_the_biggest_comes_first():
    con = store.connect(":memory:")
    old = pub(con, sha="old")
    add(con, old, 1, "Fusion", 10.0)
    con.execute("update publication set as_of = ? where publication_id = ?", [date(2026, 1, 1), old])
    new = pub(con, sha="new")
    add(con, new, 1, "Fusion", 10.0)
    add(con, new, 2, "Hydrogen", 30.0)
    add(con, new, 3, "Hydrogen", 30.0)
    assert vocab.unknown_labels(con) == [(SRC, ASOF, "Hydrogen", 60.0), (SRC, ASOF, "Fusion", 10.0)]


def test_every_word_the_code_already_groups_is_known():
    assert set(exhibits.TECH_GROUP) <= vocab.known()
    assert set(derating.CLASS_OF) <= vocab.known()


def test_the_derating_layer_prints_the_alias_as_one_word():
    con = store.connect(":memory:")
    pid = pub(con)
    add(con, pid, 1, "Wind", 100.0)
    add(con, pid, 2, "Autoproduce r", 288.0)
    got = derating.build(con)
    assert got["left_alone"] == [{"technology": "Autoproducer", "mw": 288.0}]
