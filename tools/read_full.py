"""Produce searchable chapter transcriptions and a page-to-source index from the snapshot."""
import html
import json
import re
from collections import defaultdict
from dataclasses import dataclass

from full_edition import EDITION, PARTS, compact, manifest, require, rows, text_nodes

READING = EDITION / "reading"


def anchor(p):
    return {1: "cover", 152: "back"}.get(p["page"], p["label"])


def escape(s):
    return re.sub(r"([*_\[\]\x60])", r"\\\1", html.escape(s, quote=False))


@dataclass
class Run:
    x: float
    y: float
    size: float
    bold: bool
    family: str
    value: str

    def show(self):
        label = re.sub(r"(?<=[一-龥])(?=[a-zA-Z0-9])|(?<=[a-zA-Z0-9%])(?=[一-龥])",
                       " ", self.value.strip())
        label = escape(label)
        return f"**{label}**" if self.bold and self.size >= 10.0 and label else label


def runs(n, spaces):
    result = []
    offset = 0
    for t in text_nodes(n):
        value = ""
        for c in t.text:
            if not c.isspace():
                if offset in spaces and value and not value[-1].isspace():
                    value += " "
                offset += 1
            value += c
        if value.strip():
            result.append(Run(float(t.get("x").split()[0]), float(t.get("y")),
                              float(t.get("font-size")), bool(t.get("font-weight")),
                              t.get("font-family"), value))
    return result


def flow(items):
    """Join wrapped lines within a single column. Never infer chart series or rank order."""
    items = sorted(items, key=lambda t: (t.y, t.x))
    blocks, pending = [], {}
    for r in items:
        key = (round(r.x), r.size, r.bold, r.family)
        if key in pending:
            last, block = pending[key]
            if (not r.bold and len(last.value) >= 10 and r.size >= 8
                    and 1.05*r.size < r.y - last.y < 1.92*r.size
                    and last.value[-1] not in "。！？" and re.search("[一-龥]", last.value)):
                block.value += r.value
                pending[key] = (r, block)
                continue
        blocks.append(Run(r.x, r.y, r.size, r.bold, r.family, r.value))
        pending[key] = (r, blocks[-1])

    groups = []
    for item in blocks:
        if not groups or item.y - groups[-1][0].y > 1.7:
            groups.append([])
        groups[-1].append(item)
    terms = []
    for group in groups:
        parts = sorted(group, key=lambda t: t.x)
        values = [r.show() for r in parts]
        many = sum(len(s) > 28 for s in values) >= 2
        row = ("\n\n" if many else "　·　").join(values)
        if re.match(r"^(?:[0-9]+[.] |[-+#>] )", row):
            row = "&#" + str(ord(row[0])) + ";" + row[1:]
        terms.append(row)
    return "\n\n".join(terms)


def page(p, srcs, spacing):
    n, label, title = p["page"], p["label"], p["title"]
    top = [f'<a id="p-{anchor(p)}"></a>', f"## {label}　{title}" if label != title else f"## {title}"]
    links = [f"[查看第 {n} 张版面](../pages/{n:03}.svg)"]
    if srcs:
        links.append(f"[本页来源（{len(srcs)}）](sources.md#s-{n})")
    links.append("[回到全书目录](../README.md)")
    top.append(" · ".join(links))
    if n == 1:
        return top + ["**2026 中国开源发展报告**", "China Open Source Development Report 2026",
                      "（精要版・评审稿）", "开放原子国际开源基金会　·　奇点智能研究院"]
    if n == 3:
        return top + ["编委会名单预留页。"]
    values = [t for t in runs(n, set(spacing[str(n)])) if 56 < t.y < 801 and not (n == 2 and t.y < 100)
              and not (compact(t.value) == compact(title) and t.y < 160)]
    caption = min((t.y for t in values if t.y > 260 and re.match(r"图\s*\d+[-‑–]\d+", t.value)),
                  default=0)
    # Long charts may contain hundreds of separate labels. Keep them searchable in source.
    figure = [t for t in values if 188 <= t.y < caption - 2]
    if len(figure) >= 20 and n > 17:
        top.extend([flow([t for t in values if t.y < 188]),
                    "<details><summary>展开图表文字与读数</summary>\n\n"
                    + flow(figure) + "\n\n</details>",
                    flow([t for t in values if t.y >= caption - 2])])
    else:
        top.append(flow(values))
    return [s for s in top if s]


def reading_files():
    spacing = json.loads((EDITION / "word-spaces.json").read_text(encoding="utf-8"))
    pages = manifest()["pages"]
    srcs = defaultdict(list)
    for item in rows("tables/全书逐页来源.csv"):
        srcs[int(item["PDF页序"])].append(item)
    src_lines = ["# 逐页来源　·　精要版评审稿 v1.0",
                 "[全书目录](../README.md) · [下载逐页来源表](../../../data/editions/v1.0/tables/全书逐页来源.csv)",
                 "按书页保留 1,118 条出处，涉及 750 个不同网址。动态页面可能更新，引用数字时请注明原观察期。"]
    files = {}
    for i, (key, title, start, stop, folios) in enumerate(PARTS):
        links = ["[全书目录](../README.md)"]
        if i:
            links.insert(0, f"[上一部分]({PARTS[i-1][0]}.md)")
        if i+1 < len(PARTS):
            links.append(f"[下一部分]({PARTS[i+1][0]}.md)")
        lines = [f"# {title}", " · ".join(links),
                 f"精要版・评审稿 v1.0　｜　{folios}。文字按版面位置整理，省略重复页眉与页脚。"
                 "图中空间关系、多栏排序和图片内文字请对照相应版面。"]
        for n in range(start, stop+1):
            p = pages[n-1]
            lines.extend(page(p, srcs[n], spacing))
            if not srcs[n]:
                continue
            src_lines.extend([f'<a id="s-{n}"></a>',
                              f"## [{p['label']}　{p['title']}]({key}.md#p-{anchor(p)})"])
            entries = []
            for item in srcs[n]:
                url = item["来源网址"]
                require(url.startswith("https://") and ")" not in url, url)
                entries.append(f"- [{escape(item['来源站点'])}]({url})　{escape(item['对应图表或文中位置'])}")
            src_lines.append("\n".join(entries))
        files[READING / f"{key}.md"] = "\n\n".join(lines + [" · ".join(links)]) + "\n"
    files[READING / "sources.md"] = "\n\n".join(src_lines) + "\n"
    return files
