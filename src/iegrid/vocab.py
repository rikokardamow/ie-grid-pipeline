"""The technology words the lists use, and a canary for a new one.

The grouping tables (`exhibits.TECH_GROUP`, `derating.CLASS_OF`) are fixed dictionaries: a word
they do not hold falls into "Other" or "left alone" with no note, and the load gate ties MW, not
words. `unknown_labels` finds such words on the latest live contracted editions so the weekly run
can say so. `canon` reads the one known mid-word PDF wrap as a single word; the parser and its
version are untouched, so no edition is re-parsed."""

from __future__ import annotations

import re

from iegrid import parse, store

# a word the PDF text wrapped mid-word (PARKING 2026-10-28)
ALIAS = {"Autoproduce r": "Autoproducer"}

# words the lists use that no grouping table names; the tables' own keys are added by known()
KNOWN_EXTRA = frozenset({
    "Autoproducer", "Biomass", "Hydro", "Wave", "LFG", "Biogas", "Biogas + AD", "CHP",
    "Synchronous Condenser", "Celtic Interconnector",
    "Temporary emergency generation (out of market)", "Demand", "Wind (Offshore)",
})


def canon(label: str) -> str:
    """Strip, collapse runs of spaces, and apply ALIAS."""
    one = re.sub(r"\s+", " ", label or "").strip()
    return ALIAS.get(one, one)


def known() -> set[str]:
    """Every word the code handles on purpose. Built on call: exhibits imports this module."""
    from iegrid import derating, exhibits

    return {canon(w) for w in (*exhibits.TECH_GROUP, *derating.CLASS_OF, *KNOWN_EXTRA)}


def unknown_labels(con) -> list[tuple[str, object, str, float]]:
    """(source_id, as_of, label, MW) for each technology word not in known(), on the latest live
    contracted edition of each list, biggest first."""
    rows = con.execute(f"""
        select p.source_id, p.as_of, r.technology, sum(r.mec_mw)
        from project_row r join publication p using (publication_id)
        join ({store.latest_live_sql()}) l using (publication_id)
        where p.source_id like '%contracted%' and r.parser_version = {int(parse.PARSER_VERSION)}
        group by all
    """).fetchall()
    ok = known()
    found: dict[tuple[str, object, str], float] = {}
    for source_id, as_of, tech, mw in rows:
        label = canon(tech)
        if label and label not in ok:
            key = (source_id, as_of, label)
            found[key] = found.get(key, 0.0) + float(mw or 0)
    return sorted(((s, d, t, mw) for (s, d, t), mw in found.items()),
                  key=lambda x: (-x[3], x[2], x[0]))
