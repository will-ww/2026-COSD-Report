"""Reconstruct both 152-page reading copies and the separate OpenGauge index from SVG."""
import argparse
import concurrent.futures
import io
import os
import re
import subprocess
import zipfile
from xml.etree import ElementTree as ET

import fitz

from full_edition import (BUILD, DATA, EDITION, SVG, bookmarks, manifest, navigation,
                          page_path, require, supplement)

CLEAN = BUILD / "COSD-v1.0-clean.pdf"
ELECTRONIC = BUILD / "COSD-v1.0-electronic.pdf"
INDEX = BUILD / "OpenGauge-889.pdf"
ALLOWED = {"Liberation Serif", "Noto Serif Display", "Noto Sans CJK SC", "Noto Serif CJK SC"}
PREAMBLE = r"""\documentclass{article}
\usepackage[paperwidth=595.28bp,paperheight=841.89bp,margin=0pt]{geometry}
\usepackage{xcolor,graphicx}
\pagestyle{empty}
\newcommand{\glyphat}[2]{\hbox to0pt{\char#1\hss}\kern#2bp}
\begin{document}
"""


def source(n):
    return page_path(n) if n <= 152 else EDITION / f"opengauge/{n-152:03}.svg"


def background(n):
    """Keep vector charts and original images. Position text separately with XeLaTeX."""
    svg = BUILD / f"base{n:03}.svg"
    pdf = svg.with_suffix(".pdf")
    body = re.sub(r"<text\b.*?</text>", "", source(n).read_text(encoding="utf-8"), flags=re.S)
    if pdf.is_file() and pdf.stat().st_size and svg.is_file() and body == svg.read_text(encoding="utf-8"):
        return
    svg.write_text(body, encoding="utf-8")
    pdf.unlink(missing_ok=True)
    run = subprocess.run(["inkscape", svg.name, "--export-filename=" + pdf.name],
                         cwd=BUILD, capture_output=True, text=True)
    require(run.returncode == 0 and pdf.is_file(), f"{svg.name}: {run.stderr}")


def typeset(t):
    """Encode source characters as integers. SVG text is never parsed as TeX code."""
    face = t.get("font-family")
    color = t.get("fill").lstrip("#")
    require(face in ALLOWED and re.fullmatch("[0-9a-fA-F]{6}", color), "unknown style")
    positions = [float(x) for x in t.get("x").split()]
    y, size = float(t.get("y")), float(t.get("font-size"))
    require(len(positions) == len(t.text), "each character needs an x coordinate")
    style = "/B" if t.get("font-weight") == "bold" else ""
    codes = [rf"\glyphat{{{ord(ch)}}}{{{dx-x:.4f}}}"
             for ch, x, dx in zip(t.text, positions, positions[1:] + positions[-1:])]
    # Noto maps the two different hyphens to the same glyph. Preserve the source code points.
    for i, ch in enumerate(t.text):
        if ch in "-‑":
            codes[i] = r"{\XeTeXgenerateactualtext=1 " + codes[i] + "}"
    return (rf"\put({positions[0]}bp,-{y}bp){{"
            rf'\font\face="{face}{style}:-kern;-liga" at {size}bp\face'
            rf"\color[HTML]{{{color}}}" + "".join(codes) + "}%")


def typeset_all(workers):
    BUILD.mkdir(parents=True, exist_ok=True)
    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
        list(pool.map(background, range(1, 190)))
    with (BUILD / "all.tex").open("w", encoding="utf-8") as out:
        print(PREAMBLE, file=out)
        for n in range(1, 190):
            print(r"\AddToHookNext{shipout/background}{%", file=out)
            print(r"\put(0bp,-841.89bp){\includegraphics[width=595.28bp,height=841.89bp]{"
                  + f"base{n:03}.pdf" + "}}%", file=out)
            print(r"}\AddToHookNext{shipout/foreground}{%", file=out)
            for t in ET.parse(source(n)).iter(SVG + "text"):
                print(typeset(t), file=out)
            print(r"}\null\newpage", file=out)
        print(r"\end{document}", file=out)
    with (BUILD / "xelatex.txt").open("w") as log:
        subprocess.run(["xelatex", "-halt-on-error", "-interaction=nonstopmode",
                        "-no-shell-escape", "all.tex"], cwd=BUILD, check=True,
                       stdout=log, stderr=subprocess.STDOUT)
    require("Missing character:" not in (BUILD / "all.log").read_text(errors="replace"),
            "XeLaTeX is missing one or more glyphs. Check all.log and local fonts.")


def zip_data():
    # Match the names, order, permissions, timestamps and compression of the review archive.
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as out:
        for file in sorted(p for p in DATA.rglob("*") if p.is_file()):
            name = file.relative_to(DATA).as_posix()
            info = zipfile.ZipInfo(name, (2026, 12, 9, 23, 0, 0))
            info.create_system = 3
            out.writestr(info, file.read_bytes(), compress_type=zipfile.ZIP_DEFLATED,
                         compresslevel=6)
    return buf.getvalue()


def add_links(doc, links):
    for n, items in links.items():
        page = doc[int(n) - 1]
        for rect, target in items:
            if isinstance(target, int):
                link = dict(kind=fitz.LINK_GOTO, page=target - 1, to=fitz.Point(0, 0))
            else:
                require(target.startswith("https://"), target)
                link = dict(kind=fitz.LINK_URI, uri=target)
            page.insert_link({"from": fitz.Rect(rect), **link})


def pdf(raw, start, end, info, toc):
    doc = fitz.open()
    doc.insert_pdf(raw, from_page=start - 1, to_page=end - 1)
    doc.set_metadata({"title": info["title"], "author": info["author"],
                      "subject": "COSD 2026 · v1.0 · 仓库重建校样"})
    doc.set_toc(toc)
    if info.get("page_labels"):
        doc.set_page_labels(info["page_labels"])
    return doc


def assemble():
    raw = fitz.open(BUILD / "all.pdf")
    require(len(raw) == 189, "unexpected sheet count")
    ref = supplement()
    with pdf(raw, 153, 189, ref, ref["bookmarks"]) as index:
        add_links(index, ref["links"])
        index.save(INDEX, garbage=4, deflate=True)
    with pdf(raw, 1, 152, manifest(), bookmarks()) as doc:
        doc.save(CLEAN, garbage=4, deflate=True)
    with fitz.open(CLEAN) as doc:
        add_links(doc, navigation())
        doc.embfile_add("COSD-Data-v1.0.zip", zip_data())
        doc.embfile_add(INDEX.name, INDEX.read_bytes())
        doc.save(ELECTRONIC, garbage=4, deflate=True)
    for p in [CLEAN, ELECTRONIC, INDEX]:
        print(p.name, p.stat().st_size, "bytes")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--jobs", type=int, default=min(4, os.cpu_count() or 1))
    args = cli.parse_args()
    typeset_all(args.jobs)
    assemble()
