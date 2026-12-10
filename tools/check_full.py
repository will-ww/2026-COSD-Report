"""Verify the COSD v1.0 sources, data, reading text, navigation and optionally printed copies."""
import argparse
import hashlib
import io
import json
import re
import zipfile
from collections import Counter
from decimal import Decimal
from pathlib import Path
from urllib.parse import unquote, urlsplit
from xml.etree import ElementTree as ET

from full_edition import (DATA, EDITION, PARTS, ROOT, SVG, bookmarks, compact,
                          manifest, navigation, require, rows, sha256, supplement)
from render_full import render


def digest(text):
    return hashlib.sha256(compact(text).encode("utf-8")).hexdigest()


def verify_data():
    sums = DATA / "SHA256SUMS.txt"
    checks = {name: h for h, name in (s.split("  ", 1) for s in sums.read_text(
        encoding="utf-8").splitlines())}
    files = {f.relative_to(DATA).as_posix(): f for f in DATA.rglob("*") if f.is_file()}
    require(len(files) == 204 and set(checks) == set(files) - {sums.name}, "data inventory")
    for name, h in checks.items():
        require(sha256(files[name]) == h, name)
        if name.endswith(".json"):
            json.loads(files[name].read_text(encoding="utf-8-sig"))
    srcs = rows("tables/全书逐页来源.csv")
    require(len(srcs) == 1118 and len({r["来源网址"] for r in srcs}) == 750, "sources")
    pages = manifest()["pages"]
    for r in srcs:
        require(pages[int(r["PDF页序"]) - 1]["label"] == r["印刷页码"], str(r))
    series = rows("tables/OpenHarmony_OSIDX_example.csv")
    require([r["source_month"] for r in series] ==
            [f"{y}-{m:02}" for y in (2025, 2026) for m in range(9, 12)], "seasonal window")
    scores = [Decimal(r["openrank"]) for r in series]
    require(round(sum(scores[3:]) * 100 / sum(scores[:3]), 1) == Decimal("136.6"), "p.130")
    flows = rows("tables/跨境模型复用_方向.csv")
    total = sum(int(f["全部去向"]) for f in flows)
    china = sum(int(f["全部去向"]) for f in flows if f["上游分组"] == "中国")
    require((total, china, round(100 * china / total, 1)) == (10943, 5888, 53.8), "p.91")
    models = rows("tables/模型开放分级_889个版本.csv")
    cards = rows("chapters/05/OpenGauge-889-逐版索引.csv")
    grades = {r["model_id"]: r["strict_final_grade"] for r in models}
    require(len(cards) == len(models) == len(grades) == 889, "model versions")
    require(grades == {r["完整模型ID"]: r["严格分级"] for r in cards}, "OpenGauge grades")
    links = supplement()["links"]
    for r in cards:
        require(r["模型卡"] in {item[1] for item in links[r["页码"]]}, r["完整模型ID"])
    cn = [r for r in models if r["country"] == "China"]
    licensed = [r for r in models if int(r["openness_num"]) >= 2]
    licensed_cn = [r for r in licensed if r["country"] == "China"]
    high = [r for r in licensed_cn if int(r["strict_completeness_num"]) >= 3]
    require([len(x) for x in (cn, licensed, licensed_cn, high)] == [415, 617, 354, 56],
            "pp.94–95")
    require(len(rows("evidence/分项与等级待复核的13个版本.csv")) == 13, "p.96")
    statements = rows("tables/COSD-Chapter06-32.csv")
    ids = [f"{prefix}{i+1:02}" for prefix, count in (("I", 12), ("F", 10), ("P", 10))
           for i in range(count)]
    require([v["编号"] for v in statements] == ids, "chapter 6")
    require([v["编号"] for v in rows("tables/COSD-Chapter06-Followup.csv")] == ids[12:],
            "follow-up form")
    for name, count in [("OSDI_29_candidates", 29), ("osdi-dictionary", 18),
                        ("COSD-Chapter06-Checks", 20)]:
        require(len(rows("tables/" + name + ".csv")) == count, name)
    print("204 data files · 1,118 source entries · 889 model versions · chapter 6 and sample calculations")
    return files


def verify_pages(folder, records, links, toc, expected):
    count, internal, external, marks = expected
    require(len(records) == count and len(toc) == marks, folder)
    require({int(n) for n in links} == set(range(1, count+1)), "navigation pages")
    require(all(0 < level <= 3 and title and 1 <= n <= count for level, title, n in toc), "TOC")
    require(len(list((EDITION / folder).glob("*.svg"))) == count, folder)
    kinds = Counter()
    for n, info in enumerate(records, 1):
        path = EDITION / folder / f"{n:03}.svg"
        require(n == info["page"] and sha256(path) == info["svg_sha256"], str(path))
        tree = ET.parse(path)
        require(tree.getroot().get("viewBox") == "0 0 595.28 841.89", str(path))
        text = "".join(t.text or "" for t in tree.iter(SVG + "text"))
        require(digest(text) == info["text_sha256"], str(path))
        for (x0, y0, x1, y1), target in links[str(n)]:
            require(0 <= x0 < x1 <= 595.3 and 0 <= y0 < y1 <= 841.9, (n, x0, y0, x1, y1))
            if isinstance(target, int):
                require(1 <= target <= count, (n, target))
                kinds["internal"] += 1
            else:
                require(target.startswith("https://") and urlsplit(target).netloc, target)
                kinds["external"] += 1
    require(kinds == {"internal": internal, "external": external}, str(kinds))
    print(folder, count, "pages ·", marks, "bookmarks ·", internal, "internal ·", external, "external")


def local_links():
    docs = [*EDITION.rglob("*.md"), ROOT / "README.md", ROOT / "README.en.md",
            ROOT / "report/README.md", ROOT / "AGENTS.md", *ROOT.glob("docs/*.md")]
    anchors = {}
    total = 0
    for doc in docs:
        for link in re.findall(r"(?<!!)\[[^\]\n]*\]\(([^)\n]+)\)", doc.read_text(encoding="utf-8")):
            ref = urlsplit(link)
            if ref.scheme or ref.netloc:
                continue
            target = (doc.parent / unquote(ref.path)).resolve() if ref.path else doc
            require(target.exists() and target.is_relative_to(ROOT), (doc, link))
            if ref.fragment:
                if target not in anchors:
                    ids = re.findall(r'<a id="([^"]+)">', target.read_text(encoding="utf-8"))
                    require(len(set(ids)) == len(ids), str(target))
                    anchors[target] = set(ids)
                require(unquote(ref.fragment) in anchors[target], (doc, link))
            total += 1
    print(total, "local links checked")


def verify_pdf(doc, records, links, toc, labels):
    from import_full import get_links

    require(len(doc) == len(records) and doc.get_toc() == toc, "PDF pages or bookmarks")
    require(doc.get_page_labels() == labels, "page label ranges")
    for n, p in enumerate(doc, 1):
        require(digest(p.get_text()) == records[n - 1]["text_sha256"], f"PDF text {n}")
        actual, expected = get_links(p), links.get(str(n), [])
        require(len(actual) == len(expected), f"PDF links {n}")
        for (box, dst), (rect, ref) in zip(actual, expected):
            require(dst == ref and all(abs(a - b) < 0.01 for a, b in zip(box, rect)),
                    f"PDF link area or target {n}")


def verify_copies(clean, electronic, files, original):
    import fitz
    from build_full import INDEX

    m, s = manifest(), supplement()
    if original:
        for name, path in [("clean", clean), ("electronic", electronic)]:
            require(sha256(path) == m["originals"][name]["sha256"], str(path))
    with fitz.open(clean) as c, fitz.open(electronic) as e:
        require(not c.embfile_names(), "clean PDF attachments")
        require(set(e.embfile_names()) == set(m["electronic_attachments"]), "attachments")
        verify_pdf(c, m["pages"], {}, bookmarks(), m["page_labels"])
        verify_pdf(e, m["pages"], navigation(), bookmarks(), m["page_labels"])
        raw = e.embfile_get(INDEX.name)
        if original:
            for name, info in m["electronic_attachments"].items():
                require(hashlib.sha256(e.embfile_get(name)).hexdigest() == info["sha256"], name)
        else:
            require(raw == INDEX.read_bytes(), "standalone supplement")
        with fitz.open(stream=raw, filetype="pdf") as index:
            verify_pdf(index, s["pages"], s["links"], s["bookmarks"], [])
        with zipfile.ZipFile(io.BytesIO(e.embfile_get("COSD-Data-v1.0.zip"))) as data:
            require(sorted(data.namelist()) == sorted(files), "ZIP contents")
            for name, file in files.items():
                require(data.read(name) == file.read_bytes(), name)
    print("Originals" if original else "Rebuilt copies", "verified, including both electronic attachments")


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--proofs", action="store_true", help="Check the files built by build_full.py")
    cli.add_argument("--originals", nargs=2, type=Path, metavar=("CLEAN", "ELECTRONIC"))
    args = cli.parse_args()
    m, s = manifest(), supplement()
    files = verify_data()
    require([i for _, _, a, b, _ in PARTS for i in range(a, b+1)] == list(range(1, 153)),
            "section boundaries")
    require(s["original_sha256"] == m["electronic_attachments"]["OpenGauge-889.pdf"]["sha256"],
            "index fingerprint")
    verify_pages("pages", m["pages"], navigation(), bookmarks(), (152, 1067, 1045, 183))
    verify_pages("opengauge", s["pages"], s["links"], s["bookmarks"], (37, 41, 890, 41))
    render()
    local_links()
    if args.proofs:
        from build_full import CLEAN, ELECTRONIC
        verify_copies(CLEAN, ELECTRONIC, files, original=False)
    if args.originals:
        verify_copies(*args.originals, files, original=True)


if __name__ == "__main__":
    main()
