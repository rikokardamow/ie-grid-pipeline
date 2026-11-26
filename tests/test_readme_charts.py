"""The README's charts: every image the README embeds exists, and the generator draws
all of them from a report."""

import re
from pathlib import Path

from iegrid import readme_charts, store

ROOT = store.ROOT


def test_every_readme_image_exists():
    readme = (ROOT / "README.md").read_text()
    paths = re.findall(r"!\[[^\]]*\]\(([^)]+)\)", readme)
    assert paths, "the README embeds no images"
    missing = [p for p in paths if not (ROOT / p).is_file()]
    assert not missing, missing


def test_readme_charts_are_all_generated():
    names = set(readme_charts.CHARTS)
    readme = (ROOT / "README.md").read_text()
    embedded = {Path(p).stem for p in re.findall(r"!\[[^\]]*\]\((docs/img/[^)]+)\)", readme)}
    assert embedded <= names, embedded - names


def test_generator_draws_every_chart(report_path, tmp_path):
    written = readme_charts.build_all(report_path, tmp_path)
    assert {p.name for p in written} == {f"{n}.png" for n in readme_charts.CHARTS}
    assert all(p.stat().st_size > 10_000 for p in written)
    # the paper format also writes the vector original and the LaTeX caption beside each PNG
    for n in readme_charts.CHARTS:
        assert (tmp_path / f"{n}.pdf").stat().st_size > 1_000
        assert (tmp_path / f"{n}.tex").read_text().startswith("% Written by paper_style.save")


def test_readme_gives_the_credit_the_images_no_longer_carry():
    """The images carry no credit text (it is in each .tex caption), so the README, which
    embeds only the PNGs, must give it and must not claim the charts do."""
    readme = (ROOT / "README.md").read_text()
    assert "credit lines stay on every chart" not in readme
    for text in ("Supported by EirGrid Group Data", "© ESB Networks", "OpenStreetMap contributors (ODbL)"):
        assert text in readme, text
    # the OSM credit sits next to the two figures that draw OSM data
    for image in ("map.png", "counties.png"):
        after = readme.split(f"docs/img/{image})", 1)[1][:400]
        assert "OpenStreetMap contributors (ODbL)" in after, image
    # every .tex caption names the publisher whose lists it draws
    for n in readme_charts.CHARTS:
        tex = (ROOT / "docs" / "img" / f"{n}.tex").read_text()
        assert "Supported by EirGrid Group Data" in tex or "ESB Networks" in tex, n


def _unescape(tex: str) -> str:
    return tex.replace(r"\%", "%").replace(r"\textcopyright{}", "©").replace("--", "–")


def _tex_caption(name: str) -> str:
    tex = (ROOT / "docs" / "img" / f"{name}.tex").read_text()
    return _unescape(re.search(r"\\caption\{(.*)\}\n", tex).group(1))


def _embedded_captions() -> list[tuple[str, str, str]]:
    """(file, chart name, the *Figure: ...* line after it) for each chart the README and the layer
    READMEs embed from docs/img."""
    out = []
    for path in [ROOT / "README.md", *sorted((ROOT / "docs" / "layers").glob("*/README.md"))]:
        text = path.read_text()
        for m in re.finditer(r"!\[[^\]]*\]\((?:\.\./\.\./img|docs/img)/([\w-]+)\.png\)\s*\n\s*\*Figure: (.+?)\*\s*\n", text):
            out.append((str(path.relative_to(ROOT)), m[1], m[2]))
    return out


def test_every_readme_caption_is_found():
    found = _embedded_captions()
    main = {name for file, name, _ in found if file == "README.md"}
    assert main == set(readme_charts.CHARTS)           # 16 of 16 in README.md
    assert {n for f, n, _ in found if f != "README.md"} == {"firm", "plan", "score"}


def test_each_readme_caption_says_what_the_committed_tex_caption_says():
    """The finding and the source are computed in the chart code, so a README line that differs from
    its .tex caption is a stale copy: two headline numbers in one public file."""
    bad = []
    for file, name, line in _embedded_captions():
        tex = _tex_caption(name)
        finding, _, source = line.partition(" Source: ")
        tex_source = tex.partition(" Source: ")[2]
        if not finding.startswith(tex.split(". ", 1)[0]):
            bad.append(f"{file}: {name}: finding differs from its .tex caption")
        if source != tex_source:
            bad.append(f"{file}: {name}: source differs from its .tex caption")
    assert not bad, bad
