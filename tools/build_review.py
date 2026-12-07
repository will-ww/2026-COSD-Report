"""Build the review from the current snapshot, the official partner SVGs and Chinese LaTeX."""

import argparse
import csv
import math
import shutil
import subprocess
import sys
from pathlib import Path
from monitor import ROOT, default_release, verify

BRAND = ROOT / "brand/cosd/v0.3"
sys.path.insert(0, str(BRAND / "source"))
from drawing import Canvas
from identity import generate


def chart(rel, meta):
    with (rel / "monthly.csv").open() as f:
        points = list(csv.DictReader(f))
    n = meta["through_month"]
    series = [
        [float(r["openrank"]) for r in points if r["month"].startswith(str(year))]
        for year in (2025, 2026)
    ]
    ceiling = max(100, 100 * math.ceil(max(map(max, series)) / 100))
    c = Canvas(
        173,
        62,
        "图 1-2　Apache Doris 主仓月度 OpenRank",
        f"两年 1—{n} 月的 OpenDigger 分值。2025 年绿虚线方块，2026 年红实线圆点。",
    )
    c.rect(0, 0, 173, 62, "paper")
    c.text(4, 7, "图 1-2　月度 OpenRank", 11, "ink", True)
    c.text(101, 7, "2025", 8.4, "jade", True)
    c.line(114, 6, 121, 6, "jade", 1.2, True)
    c.rect(117, 5, 1.7, 1.7, "jade")
    c.text(132, 7, "2026", 8.4, "red", True)
    c.line(145, 6, 152, 6, "red", 1.3)
    c.dot(148.4, 6, 1, "red")
    xstart, xend, top, bottom = 15, 163, 13, 51
    ypos = lambda value: bottom - value / ceiling * (bottom - top)
    for k in range(4):
        val = ceiling * k / 3
        y = ypos(val)
        c.text(12.1, y + 1, str(round(val)), 7.6, "muted", anchor="right")
        c.line(xstart, y, xend, y, "rule", 0.4)
    for m in range(n):
        c.text(
            xstart + (xend - xstart) * m / (n - 1),
            57.2,
            str(m + 1) + "月",
            7.5,
            "muted",
            anchor="center",
        )
    for idx, values in enumerate(series):
        col = ("jade", "red")[idx]
        xy = [
            (xstart + (xend - xstart) * m / (n - 1), ypos(v))
            for m, v in enumerate(values)
        ]
        for a, b in zip(xy, xy[1:]):
            c.line(*a, *b, col, 1.39, idx == 0)
        for x, y in xy:
            if idx == 0:
                c.rect(x - 0.78, y - 0.78, 1.56, 1.56, col)
            else:
                c.dot(x, y, 1.02, col)
    c.svg(BRAND / "templates/monitor.svg", ("173mm", "62mm"))


def convert(src, out, args=()):
    subprocess.run(
        ["inkscape", str(src), *args, "-o", str(out)],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )


def fontsetup(out):
    from fontTools.ttLib import TTFont

    for family in ("Serif", "Sans"):
        for style in ("Regular", "Bold"):
            key = "Noto " + family + " CJK SC:style=" + style
            result = subprocess.check_output(
                ["fc-match", "-f", "%{file}\n%{index}", key], text=True
            ).splitlines()
            file, idx = result[0], int(result[1] or 0)
            dst = out / f"{family}{style}.otf"
            if not dst.exists():
                font = TTFont(file, fontNumber=idx)
                # Each TTC face has a separate cmap, but the shared CFF header can name the Japanese face.
                if "CFF " in font:
                    cff = font["CFF "].cff
                    cff.fontNames[0] = font["name"].getDebugName(6)
                font.save(dst)
                font.close()
    (out / "fonts.tex").write_text(
        "\\setmainfont[Path=./,BoldFont=SerifBold.otf]{SerifRegular.otf}\n\\setsansfont[Path=./,BoldFont=SansBold.otf]{SansRegular.otf}\n"
    )


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out", type=Path, default=ROOT / "build")
    p.add_argument("--figures-only", action="store_true")
    a = p.parse_args()
    out = a.out.resolve()
    out.mkdir(parents=True, exist_ok=True)
    rel = default_release()
    m = verify(rel)
    generate()
    chart(rel, m)
    tpl = BRAND / "templates"
    convert(tpl / "cover.svg", tpl / "cover-preview.png", ["-w", "410"])
    if a.figures_only:
        return
    import fitz

    for obj in ("cover", "monitor"):
        convert(tpl / (obj + ".svg"), out / (obj + ".pdf"))
    shutil.copyfile(tpl / "cosd-colors.tex", out / "cosd-colors.tex")
    shutil.copyfile(ROOT / "report/review.tex", out / "review.tex")
    b, c = m["observations"]
    month = m["through_month"]
    d = {
        "CurrentLabel": f"2026 年 1—{month} 月",
        "MonthNum": str(month),
        "FreezeDate": m["snapshot_date"],
        "BaseMean": b["openrank_mean"],
        "CurMean": c["openrank_mean"],
        "CurIndex": c["osidx_X01"],
        "BaseOD": f"{b['accepted_events']:,}",
        "CurOD": f"{c['accepted_events']:,}",
        "BaseGH": f"{b['github_merged_prs']:,}",
        "CurGH": f"{c['github_merged_prs']:,}",
    }
    (out / "observations.tex").write_text(
        "".join("\\newcommand{\\" + k + "}{" + v + "}\n" for k, v in d.items())
    )
    fontsetup(out)
    for i in range(2):
        with (out / f"pass{i + 1}.log").open("w") as log:
            subprocess.run(
                [
                    "xelatex",
                    "-halt-on-error",
                    "-interaction=nonstopmode",
                    "-no-shell-escape",
                    "review.tex",
                ],
                cwd=out,
                stdout=log,
                stderr=subprocess.STDOUT,
                check=True,
            )
    doc = fitz.open(out / "cover.pdf")
    body = fitz.open(out / "review.pdf")
    if len(doc) != 1 or len(body) != 5:
        raise ValueError(
            f"Expected 1 cover and 5 core pages; got {len(doc)} + {len(body)}"
        )
    doc.insert_pdf(body)
    doc.set_metadata(
        {
            "title": "2026 中国开源发展报告 · 联合编制基线与第一章策划",
            "author": "开放原子国际开源基金会、奇点智能研究院",
            "subject": "编写组评审稿 v0.3 · " + m["id"],
        }
    )
    doc.set_toc(
        [
            [1, t, i]
            for i, t in enumerate(
                (
                    "封面与共同牵头单位",
                    "年度编制基线",
                    "第一章策划",
                    "1.1 中国发起与共同维护",
                    "1.1 同仓同窗观测",
                    "方法与国际合作",
                ),
                1,
            )
        ]
    )
    doc.save(out / "COSD-review.pdf", garbage=4, deflate=True)
    print(out / "COSD-review.pdf")


if __name__ == "__main__":
    main()
