"""Rebuild the reviewed COSD front matter and first chapter from a clean checkout."""
import argparse
import hashlib
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path
from xml.etree import ElementTree as ET

import fitz

from build_review import fontsetup

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "build/opening"
FRONT = ROOT / "chapters/front-matter"
CHAPTER = ROOT / "chapters/01"
MANIFEST = json.loads((ROOT / "report/opening-baseline.json").read_text())
SVG = "{http://www.w3.org/2000/svg}"


def check_original(path, key):
    if path is None:
        return
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    if digest.hexdigest() != MANIFEST["reference_inputs"][key]["sha256"]:
        raise ValueError(f"Source does not match the reviewed edition: {path.name}")


def inset(destination, drawing, width, height):
    with fitz.open() as pdf:
        page = pdf.new_page(width=width, height=height)
        page.insert_image(page.rect, filename=str(drawing), keep_proportion=False)
        pdf.save(destination, garbage=4, deflate=True)


def maps(out):
    source = ET.parse(FRONT / "figures/map-land.svg").getroot()
    _, _, width, height = map(float, source.attrib["viewBox"].split())
    paths = source.find(f"{SVG}g[@id='land']").findall(f"{SVG}path")
    locations = [fitz.Point(float(row.attrib["cx"]), float(row.attrib["cy"]))
                 for row in source.find(f"{SVG}g[@id='locations']")]
    brazil, germany, china = locations
    jade, muted = (.19, .37, .32), (.78, .83, .79)
    for variant in (1, 2, 3):
        with fitz.open() as pdf:
            page = pdf.new_page(width=width, height=height)
            for entry in paths:
                shape = page.new_shape()
                for command, numbers in re.findall(r"([MLC])([^MLCZ]+)", entry.attrib["d"]):
                    values = iter(map(float, numbers.split()))
                    points = [fitz.Point(x, y) for x, y in zip(values, values)]
                    if command == "L":
                        shape.draw_line(current, points[0])
                    elif command == "C":
                        shape.draw_bezier(current, *points)
                    current = points[-1]
                shape.finish(color=(.98, .99, .97), fill=(.85, .89, .86), width=.14, closePath=True)
                shape.commit()
            if variant in (2, 3):
                for start, lift in [(brazil, 21), (germany, 11)]:
                    shape = page.new_shape()
                    dx = china.x - start.x
                    shape.draw_bezier(start, fitz.Point(start.x + dx * .32, start.y - lift),
                                      fitz.Point(china.x - dx * .31, china.y - lift), china)
                    shape.finish(color=jade if variant == 2 else muted,
                                 width=1.05 if variant == 2 else .8, closePath=False)
                    shape.commit()
            for point in locations:
                highlighted = point == china if variant == 3 else point != china
                if highlighted:
                    page.draw_circle(point, 5.2, color=jade, width=.65)
                    page.draw_circle(point, 3.25, color=(1, 1, 1), fill=jade, width=.35)
                else:
                    page.draw_circle(point, 2.75, color=muted, fill=(1, 1, 1), width=.85)
            pdf.save(out / f"geo-reading-{variant}.pdf", deflate=True)


def compile_tex(out, name):
    with (out / f"{name}-build.log").open("w") as log:
        for _ in range(2):
            subprocess.run(["xelatex", "-halt-on-error", "-interaction=nonstopmode", f"{name}.tex"],
                           cwd=out, stdout=log, check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--gosd-pdf", type=Path, help="Optional original GOSD v1.12 for the reading-guide inset")
    parser.add_argument("--certificate-pdf", type=Path, help="Optional original OAOH20220900019 certificate")
    args = parser.parse_args()
    check_original(args.gosd_pdf, "gosd_print")
    check_original(args.certificate_pdf, "certificate")
    front, chapter = WORK / "front", WORK / "chapter1"
    for directory in (front, chapter):
        directory.mkdir(exist_ok=True, parents=True)
    fontsetup(front)
    for family in ("Sans", "Serif"):
        for style in ("Regular", "Bold"):
            filename = f"{family}{style}.otf"
            target = chapter / filename
            if not target.exists():
                shutil.copyfile(front / filename, target)

    for logo in ("openatom", "singularity"):
        subprocess.run(["inkscape", str(ROOT / "brand/partners" / f"{logo}.svg"),
                        "--export-type=pdf", "--export-area-page", "-o", str(front / f"{logo}.pdf")],
                       check=True, stdout=subprocess.DEVNULL)
    maps(front)
    if args.gosd_pdf:
        index = MANIFEST["reference_inputs"]["gosd_print"]["page_index"]
        with fitz.open(args.gosd_pdf) as source, fitz.open() as pdf:
            pdf.insert_pdf(source, from_page=index, to_page=index, links=False, annots=False)
            pdf.save(front / "reading-original.pdf", garbage=4, deflate=True)
    else:
        inset(front / "reading-original.pdf", FRONT / "figures/gosd-figure-2-1.png", 595.28, 841.89)
    if args.certificate_pdf:
        shutil.copyfile(args.certificate_pdf, chapter / "product-certificate.pdf")
    else:
        inset(chapter / "product-certificate.pdf", CHAPTER / "figures/OAOH20220900019.jpg", 540, 780)

    subprocess.run([sys.executable, str(FRONT / "front.py")], check=True)
    compile_tex(front, "front")
    subprocess.run([sys.executable, str(FRONT / "finalize.py")], check=True)
    subprocess.run([sys.executable, str(CHAPTER / "chapter.py")], check=True)
    compile_tex(chapter, "chapter")
    subprocess.run([sys.executable, str(CHAPTER / "chapter.py"), "--finish"], check=True)
    for source in ("OSDI_29_candidates.csv", "OpenHarmony_OSIDX_example.csv"):
        if (chapter / source).read_bytes() != (CHAPTER / "data" / source).read_bytes():
            raise ValueError(f"Embedded data differ from the frozen table: {source}")
    print(WORK / "review")


if __name__ == "__main__":
    main()
