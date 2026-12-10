"""Recover the fixed v1.0 layout and navigation from the two separately held review copies.

Only needed to reproduce the initial import. Normal builds read the editable SVGs.
No PDF objects, font programs, private paths or attachments are stored in the SVGs.
"""
import argparse
import hashlib
import io
import json
import re
import zipfile
from collections import Counter
from pathlib import Path
from xml.etree import ElementTree as ET
from xml.sax.saxutils import escape

import fitz

from full_edition import (DATA, EDITION, PARTS, SVG, bookmarks, compact, glyphs,
                          page_path, require, rows, sha256)

ORIGINALS = {
    "clean": "4a33f8b23e6e2b5859839135189e1f8f5cdccf61203325dbdc0108da7b401ec8",
    "electronic": "5be30f2b06a63afaf7770468d7899564d01b122bf58a7690bd8b1f9c7e968c75",
}
FACES = {
    "NotoSansCJKjp": "Noto Sans CJK SC",
    "NotoSansCJKsc": "Noto Sans CJK SC",
    "NotoSerifCJKjp": "Noto Serif CJK SC",
    "NotoSerifCJKsc": "Noto Serif CJK SC",
    "LiberationSerif": "Liberation Serif",
    "NotoSerifDisplay": "Noto Serif Display",
    "AlibabaPuHuiTi": "Noto Sans CJK SC",
}


def number(n):
    return f"{n:.4f}".rstrip("0").rstrip(".")


def lettering(match):
    """Keep individual glyph positions, using absolute page coordinates in points."""
    t = ET.fromstring(match[0])
    a, b, c, d, x, y = map(float, t.get("transform")[7:-1].split())
    require(a == d and b == c == 0 and len(t) == 1, "unexpected text transform")
    span = t[0]
    positions = [number(x + a * float(v)) for v in span.get("x").split()]
    require(len(positions) == len(span.text), "glyph mapping")
    size = number(float(t.get("font-size")) * a)
    base = number(y + d * float(span.get("y")))
    face = FACES[t.get("font-family")]
    bold = ' font-weight="bold"' if t.get("font-weight") else ""
    color = t.get("fill", "#000000")
    return (f'<text x="{" ".join(positions)}" y="{base}" fill="{color}" '
            f'font-size="{size}" font-family="{face}"{bold} xml:space="preserve">'
            f'{escape(span.text)}</text>')


def drawing(page, title):
    svg = page.get_svg_image(text_as_path=False)
    svg = svg.replace('width="595.28" height="841.89"', 'width="595.28pt" height="841.89pt"', 1)
    svg = svg.replace(">\n", ">\n<title>" + escape(title) + "</title>\n", 1)
    svg = re.sub(r"<text\b.*?</text>", lettering, svg, flags=re.S)
    return "\n".join(line.rstrip() for line in svg.split("\n")).strip() + "\n"


def get_links(page):
    result = []
    for link in page.get_links():
        target = link["page"] + 1 if link["kind"] == fitz.LINK_GOTO else link["uri"]
        result.append([[round(x, 4) for x in link["from"]], target])
    return result


def recover_index(electronic):
    """Recover the standalone 37-page OpenGauge supplement without renumbering the book."""
    raw = electronic.embfile_get("OpenGauge-889.pdf")
    doc = fitz.open(stream=raw, filetype="pdf")
    require(len(doc) == 37, "OpenGauge supplement")
    folder = EDITION / "opengauge"
    folder.mkdir(exist_ok=True)
    titles = {n: t for _, t, n in doc.get_toc()}
    pages = []
    for n, p in enumerate(doc, 1):
        path = folder / f"{n:03}.svg"
        path.write_text(drawing(p, titles[n]), encoding="utf-8")
        text = compact("".join(t.text or "" for t in ET.parse(path).iter(SVG + "text")))
        require(text == compact(p.get_text()), f"OpenGauge {n}")
        pages.append({"page": n, "title": titles[n], "svg_sha256": sha256(path),
                      "text_sha256": hashlib.sha256(text.encode()).hexdigest()})
    info = {"title": doc.metadata["title"], "author": doc.metadata["author"],
            "original_sha256": hashlib.sha256(raw).hexdigest(),
            "bookmarks": doc.get_toc(), "pages": pages,
            "links": {str(n): get_links(p) for n, p in enumerate(doc, 1)}}
    (folder / "index.json").write_text(json.dumps(info, ensure_ascii=False, indent=2) + "\n",
                                       encoding="utf-8")


def import_copies(paths):
    for key, p in paths.items():
        require(sha256(p) == ORIGINALS[key], f"Unrecognized {key} copy")
    (EDITION / "pages").mkdir(exist_ok=True, parents=True)
    clean = fitz.open(paths["clean"])
    electronic = fitz.open(paths["electronic"])
    require(clean.get_toc() == electronic.get_toc() == bookmarks(), "bookmark table")
    require(len(clean) == len(electronic) == 152 and not clean.embfile_names(), "page count")
    recover_index(electronic)
    attachments = {}
    for name in electronic.embfile_names():
        raw = electronic.embfile_get(name)
        attachments[name] = {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}
        if name == "COSD-Data-v1.0.zip":
            with zipfile.ZipFile(io.BytesIO(raw)) as z:
                files = {i.filename for i in z.infolist() if not i.is_dir()}
                require(files == {p.relative_to(DATA).as_posix() for p in DATA.rglob("*")
                                  if p.is_file()}, "attachment file list")
                for name_in_zip in files:
                    require(z.read(name_in_zip) == (DATA / name_in_zip).read_bytes(), name_in_zip)
                attachments[name]["files"] = len(files)
    titles = {n: title for _, title, n in bookmarks()}
    labels = {int(r["PDF页序"]): r["印刷页码"] for r in rows("tables/页码与书签.csv")}
    links, pages, spacing = {}, [], {}
    counts = Counter()
    for n, p in enumerate(clean, 1):
        other = electronic[n - 1]
        require(p.get_text() == other.get_text() and not p.get_links(), f"originals {n}")
        page_path(n).write_text(drawing(p, labels[n] + "　" + titles[n]), encoding="utf-8")
        text = compact(p.get_text())
        # PDF words can be separated by horizontal advances instead of space characters.
        spacing[str(n)] = [i for i, m in enumerate(re.finditer(r"(\s*)\S", p.get_text()))
                           if m[1] == " "]
        require(text == glyphs(n), f"lost letters on PDF page {n}")
        links[str(n)] = get_links(other)
        counts.update("internal" if isinstance(t, int) else "external" for _, t in links[str(n)])
        pages.append({"page": n, "label": labels[n], "title": titles[n],
                      "text_sha256": hashlib.sha256(text.encode()).hexdigest(),
                      "svg_sha256": sha256(page_path(n))})
    info = {
        "edition": "1.0", "date": "2026-12-09", "archived_on": "2026-12-10",
        "title": clean.metadata["title"], "author": clean.metadata["author"],
        "status": "精要版・评审稿。编委会、机构签发和年末实绩另行核定。",
        "repository_base": "cc5c62b371f0dd64f8f214650f06deaaf355a488",
        "global_main": ["2025-07-01", "2026-06-30"],
        "china_target": ["2026-01-01", "2026-12-31"],
        "china_regular_through": "2026-11-30",
        "originals": {k: {"filename": p.name, "bytes": p.stat().st_size, "sha256": ORIGINALS[k]}
                      for k, p in paths.items()},
        "electronic_attachments": attachments, "page_count": len(pages),
        "bookmarks": len(bookmarks()), "electronic_links": dict(counts),
        "parts": [{"id": key, "title": t, "start": a, "end": b, "folios": f}
                  for key, t, a, b, f in PARTS],
        "page_labels": clean.get_page_labels(),
        "text_hash": "SHA-256 of UTF-8 text in drawing order, excluding whitespace",
        "pages": pages,
    }
    (EDITION / "manifest.json").write_text(json.dumps(info, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (EDITION / "navigation.json").write_text("{\n" + ",\n".join(
        f'  "{k}": ' + json.dumps(v, ensure_ascii=False) for k, v in links.items()) + "\n}\n", encoding="utf-8")
    (EDITION / "word-spaces.json").write_text(
        json.dumps(spacing, ensure_ascii=False) + "\n", encoding="utf-8")
    print(len(pages), "pages.", counts, "Attachments", attachments)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("clean", type=Path)
    cli.add_argument("electronic", type=Path)
    cli.add_argument("--restore", action="store_true", help="Overwrite the v1.0 recovery files")
    args = cli.parse_args()
    require(args.restore or not (EDITION / "manifest.json").exists(), "Use --restore to overwrite")
    import_copies({"clean": args.clean, "electronic": args.electronic})
