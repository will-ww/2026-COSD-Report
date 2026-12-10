"""Build the page index from the archived bookmark and page tables."""
import argparse
from collections import Counter

from full_edition import EDITION, PARTS, manifest, require, rows


def index():
    pages = manifest()["pages"]
    counts = Counter(int(r["PDF页序"]) for r in rows("tables/全书逐页来源.csv"))
    lines = [
        "# 2026 中国开源发展报告　·　全书目录",
        "",
        "[首页](../../README.md) · [页码与书签](../../data/editions/v1.0/tables/页码与书签.csv) · "
        "[逐页来源](../../data/editions/v1.0/tables/全书逐页来源.csv) · [复算说明](../../data/editions/v1.0/说明.md)",
        "",
        "精要版・评审稿 v1.0。点选标题打开该页可编辑 SVG。文件名按物理页序排列，正文第 1 页对应 018.svg。"
        "来源栏列出逐页来源表的记录数，空栏表示该表未单独列项。全书共 1,118 条记录，涉及 750 个不同网址。",
        "",
        "两份送审件的指纹、页码和书签见[版本清单](manifest.json)。"
        "[导航](navigation.json)保留电子版的可点击区域及目标。复原的 SVG 保留文字位置、矢量图形和原有位图。"
        "阅读器的字体替换可能改变字形。图中项目和机构标识归各权利人所有。"
        "[Lobe Icons 许可](Lobe-Icons-LICENSE.txt)随页保留。",
    ]
    for key, title, start, end, folios in PARTS:
        lines += ["", f'<a id="part-{key}"></a>', "", f"## {title}", "",
                  "| 书页 | 标题与版式 | 页序 | 来源 |", "|---|---|---:|---:|"]
        for n in range(start, end + 1):
            p = pages[n - 1]
            lines.append(f"| {p['label']} | [{p['title']}](pages/{n:03}.svg) | {n} | {counts[n] or '—'} |")
    return "\n".join(lines) + "\n"


def render(write=False):
    files = {EDITION / "README.md": index()}
    for path, content in files.items():
        if write:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8")
        require(path.read_text(encoding="utf-8") == content, str(path))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--write", action="store_true")
    render(cli.parse_args().write)
