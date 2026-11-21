"""RISK.md names every source the weekly run fetches, so a list cannot be added without a line
about how it can break."""

from iegrid import sources, store


def test_risk_md_names_every_source_id():
    text = (store.ROOT / "RISK.md").read_text()
    missing = [s.source_id for s in sources.SOURCES if s.source_id not in text]
    assert len(sources.SOURCES) == 8
    assert missing == []
