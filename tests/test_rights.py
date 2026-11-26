"""RIGHTS.md is the rights register of a public repository: every host cited in a tracked
data file has a row that names that file, every row has a class a to d, and a class d row can
never be silent (it carries the words "owner to read")."""

import csv
import re
from itertools import takewhile
from pathlib import Path
from urllib.parse import urlparse

from iegrid import readme_charts, store

ROOT = store.ROOT
DATA = ROOT / "src" / "iegrid" / "data"
CLASSES = {"a", "b", "c", "d"}


def parse_register(text: str) -> list[dict[str, str]]:
    """The rows of the markdown table whose header has a `class` column."""
    every = text.splitlines()
    head = next(i for i, ln in enumerate(every) if ln.startswith("|") and "| class |" in ln)
    cols = [c.strip() for c in every[head].strip().strip("|").split("|")]
    rows = []
    for ln in takewhile(lambda ln: ln.startswith("|"), every[head + 2:]):  # skip the |---| rule; stop at the table's end
        cells = [c.strip() for c in ln.strip().strip("|").split(" | ")]
        assert len(cells) == len(cols), ln[:80]
        rows.append(dict(zip(cols, cells, strict=True)))
    return rows


def cited_hosts(data_dir: Path = DATA) -> dict[str, set[str]]:
    """host -> the CSV files that cite it, from every column holding a URL."""
    out: dict[str, set[str]] = {}
    for path in sorted(data_dir.glob("*.csv")):
        with path.open(newline="") as fh:
            for row in csv.DictReader(fh):
                for key, val in row.items():
                    if key and key.endswith("url") and val and val.strip():
                        host = (urlparse(val.strip()).hostname or "").lower()
                        out.setdefault(host.removeprefix("www."), set()).add(path.name)
    return out


def missing(hosts: dict[str, set[str]], rows: list[dict[str, str]]) -> list[str]:
    """Hosts with no row that both names the host and the file that cites it."""
    bad = []
    for host, files in sorted(hosts.items()):
        for name in sorted(files):
            ok = any(
                host in {h.strip().lower().removeprefix("www.") for h in r["hosts"].split(",")}
                and name in r["where it appears"]
                for r in rows
            )
            if not ok:
                bad.append(f"{host} ({name})")
    return bad


REGISTER = (ROOT / "RIGHTS.md").read_text()


def test_every_cited_host_has_a_row_naming_the_file_that_cites_it():
    hosts = cited_hosts()
    assert len(hosts) == 16, sorted(hosts)  # the 16 hosts of the eight CSVs on 2026-11-21
    assert missing(hosts, parse_register(REGISTER)) == []


def test_a_planted_host_is_named_as_missing(tmp_path):
    (tmp_path / "x.csv").write_text("ref,source_url\nA1,https://example.org/x\n")
    found = missing(cited_hosts(tmp_path), parse_register(REGISTER))
    assert found == ["example.org (x.csv)"]


def test_every_row_has_a_class_a_to_d():
    rows = parse_register(REGISTER)
    assert len(rows) >= 10
    assert {r["class"] for r in rows} <= CLASSES
    assert all(re.fullmatch(r"\d{4}-\d{2}-\d{2}.*", r["read on"]) for r in rows)
    assert all(r["read by"] for r in rows)


def test_a_class_d_row_always_says_owner_to_read():
    rows = [r for r in parse_register(REGISTER) if r["class"] == "d"]
    assert rows
    assert [r["source_id"] for r in rows if "owner to read" not in r["licence, as read"]] == []


def test_every_class_d_data_file_is_named_in_the_notice():
    """NOTICE is the public credits file: a tracked data file the register holds as class d must be
    named there too, so the open rights question is visible in a second public file."""
    on_disk = {p.name for p in DATA.iterdir() if p.is_file()}
    named = set()
    for r in parse_register(REGISTER):
        if r["class"] == "d":
            named |= {n for n in on_disk if n in r["where it appears"]}
    assert named == {"derating.csv", "adequacy.csv", "plan_editions.csv", "external_checks.csv",
                     "resolutions.csv", "cited_counties.csv", "cited_stations.csv"}
    notice = (ROOT / "NOTICE").read_text()
    assert [n for n in sorted(named) if n not in notice] == []
    assert notice.count("RIGHTS.md") == 1


def test_a_paper_export_cannot_be_committed_by_accident():
    """No figure here is public domain, so ops/export_paper_figures.py's output (paper/) stays untracked,
    with an anchored ignore pattern."""
    assert "/paper/" in (ROOT / ".gitignore").read_text().splitlines()


def chart_register(text: str = REGISTER) -> dict[str, tuple[str, set[str]]]:
    """chart -> (report fields, source_ids) from the table under "Charts and the sources they draw on"."""
    body = text.split("## Charts and the sources they draw on", 1)[1]
    rows = [[c.strip() for c in ln.strip().strip("|").split(" | ")] for ln in body.splitlines()
            if ln.startswith("| `")]
    return {r[0].strip("`"): (r[1], {s.strip() for s in r[2].split(",")}) for r in rows}


def test_every_chart_has_a_sources_row_and_the_class_d_set_is_the_one_named():
    """A new chart cannot be added to readme_charts.CHARTS without saying which sources it draws on, and a
    chart cannot start drawing on a class d source without the register (and its named set) changing."""
    charts = chart_register()
    assert set(charts) == set(readme_charts.CHARTS)                    # 16 charts, one row each
    classes = {r["source_id"]: r["class"] for r in parse_register(REGISTER)}
    assert all(sid in classes for _, sids in charts.values() for sid in sids)
    class_d = {name for name, (_, sids) in charts.items() if any(classes[s] == "d" for s in sids)}
    named = re.search(r"Charts drawing on a class d source \((\d+) of (\d+)\): ([^.]+)\.", REGISTER)
    assert named and (int(named[1]), int(named[2])) == (len(class_d), len(readme_charts.CHARTS))
    assert set(re.findall(r"`([\w-]+)`", named[3])) == class_d
    assert class_d == {"firm", "plan", "score", "external", "left", "counties", "map"}   # 7 of 16
