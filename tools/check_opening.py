"""Verify the opening's archived data, reading files and optionally the rebuilt print editions."""
import argparse
import csv
import json
from decimal import Decimal
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
FRONT = ROOT / "chapters/front-matter"
CHAPTER = ROOT / "chapters/01"
MANIFEST = ROOT / "report/opening-baseline.json"


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def check_sources():
    manifest = read(MANIFEST)
    observed = read(FRONT / "data/observations.json")
    findings = observed["china_findings"]
    require(observed["cutoff"] == "2026-11-30" and manifest["baseline"] == "0.4", "Edition or observation window")
    for part, folder in [("front", FRONT), ("chapter1", CHAPTER)]:
        info = manifest["parts"][part]
        require((ROOT / info["print_source"]).is_file(), part)
        require((folder / "manuscript.md").read_text().count('<a id="p-') == info["pages"], part + " reading pages")

    table = rows(CHAPTER / "data/OSDI_29_candidates.csv")
    catalog = read(CHAPTER / "data/gosd-osdi-candidates.json")
    expected = [(d["id"], i["name"]) for g in catalog["groups"]
                for d in g["dimensions"] for i in d["indicators"]]
    require(len(table) == 29 and [(r["dimension"], r["candidate"]) for r in table] == expected, "Candidate table")
    cross = rows(ROOT / "data/osdi-crosswalk.csv")
    clean = lambda v: "".join(v.split())
    listed = [(d["dimension"], clean(name)) for d in cross for name in d["original_candidates"].split("、")]
    require(listed == [(d, clean(n)) for d, n in expected], "Dimension crosswalk")

    rank = read(CHAPTER / "data/atomgit-openharmony-docs-openrank.json")
    sample = rows(CHAPTER / "data/OpenHarmony_OSIDX_example.csv")
    require([r["source_month"] for r in sample] ==
            [f"{year}-{month}" for year in (2025, 2026) for month in ("09", "10", "11")], "Comparable window")
    vals = []
    for row in sample:
        v = Decimal(row["openrank"])
        require(v == Decimal(str(rank[row["source_month"]])) and row["repository"] == "openharmony/docs"
                and row["platform"] == "AtomGit", "OpenRank source value")
        vals.append(v)
    index = (sum(vals[3:]) * 100 / sum(vals[:3])).quantize(Decimal("0.1"))
    require(index == Decimal(observed["sep_nov_index"]) == Decimal("136.6"), "OSIDX example")

    flows = rows(CHAPTER / "data/model-flows-2026-09-13.csv")
    model = findings["cross_border"]
    require(sum(int(r["weight"]) for r in flows) == model["known_both_cross_border"] and
            sum(int(r["weight"]) for r in flows if r["source"] == "CN") == model["china_base"],
            "Identifiable cross-border model relations")

    for month in ("1", "2"):
        board = read(FRONT / f"data/foundation-2026{month}.json")["data"]
        scores = {r["id"]: r["openrank"] for r in board}
        for tag, score in findings["foundation"]["monthly"][month].items():
            require(scores[":foundations/" + tag] == score, "Foundation month " + month)
    project = read(FRONT / "data/project-202611.json")["data"]
    for a, b in zip(project, findings["project_board"]["top3"]):
        require(all(a[k] == b[k] for k in ("name", "openrank", "rank", "participants")), "November project board")
    city = findings["city_models"]
    supply = read(FRONT / "data/model-download-evidence.json")
    values = {r["name"]: r["models"]["downloads"] for r in supply["org"]}
    require(supply["national"]["downloads"] == city["model_downloads_cn"] and
            all(values[key] == count for key, count in city["hangzhou_accounts"].items()), "City downloads")

    figure = ET.parse(CHAPTER / "figures/figure-1-5.svg")
    labels = "".join(figure.getroot().itertext())
    require(all(s in labels for s in ("开源项目", "开源标准", "开放生态")), "Figure 1-5 vertices")


def check_print():
    import fitz
    from render_opening_text import render
    builds = ROOT / "build/opening/review"
    for part, info in read(MANIFEST)["parts"].items():
        with fitz.open(builds / f"{part}-v{info['version']}.pdf") as pdf:
            require(len(pdf) == info["pages"] and len(pdf.get_toc()) == info["bookmarks"], part + " navigation")
            require(pdf.embfile_names() == info["attachments"], part + " attachments")
            for name in info["attachments"]:
                path = CHAPTER / "data" / name
                if not path.exists():
                    path = ROOT / "data" / name
                require(pdf.embfile_get(name) == path.read_bytes(), part + " " + name)
            links = [link for page in pdf for link in page.get_links()]
            if part == "front":
                require(sum(link["kind"] == fitz.LINK_GOTO for link in links) == 9, "Front contents links")
            else:
                require(sum(link["kind"] == fitz.LINK_URI for link in links) == 43, "Chapter sources")
            for page in pdf:
                require(abs(page.rect.width - 595.276) < 1 and abs(page.rect.height - 841.89) < 1, "A4 geometry")
        path, text = render(part)
        require(path.read_text(encoding="utf-8") == text, part + " reading text")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--print", dest="check_pdf", action="store_true", help="Also inspect the two locally rebuilt PDFs")
    args = parser.parse_args()
    check_sources()
    if args.check_pdf:
        check_print()
    print("Opening sources and data verified." if not args.check_pdf else "Verified all 24 print pages, navigation, attachments and reading text.")
