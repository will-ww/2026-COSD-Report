"""Export the print pages as GitHub-readable text, including the first chapter's indicator table."""
import argparse
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "build/opening"
ROMAN = "cover i ii iii iv v vi vii viii ix x xi xii xiii xiv xv".split()


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def candidate_table():
    rows = ["| 观察维度 | 候选指标 | 要回答的问题 | 用途 | SDG 参照 |",
            "| --- | --- | --- | --- | --- |"]
    with (ROOT / "chapters/01/data/OSDI_29_candidates.csv").open(encoding="utf-8-sig") as stream:
        for item in csv.DictReader(stream):
            role = {"核": "核心", "诊": "诊断", "驱": "驱动"}[item["use"]]
            question = item["question"]
            if item["candidate"].replace(" ", "") == "高质量PR合入量":
                question = "多少修改请求（PR）符合质量要求并获采纳？"
            cells = (item["dimension"] + " " + item["dimension_name"], item["candidate"],
                     question, role, item["sdg_research_reference"])
            rows.append("| " + " | ".join(cells) + " |")
    return "\n".join(rows)


def render(part):
    is_front = part == "front"
    department = "front-matter" if is_front else "01"
    directory = ROOT / "chapters" / department
    title = "卷首 · v0.13" if is_front else "第一章　从开放协作到公共价值 · v0.3"
    lines = ["# " + title, "本页收录送审版正文、图题和图中读数，沿用印刷页码。[页次、图件与来源](README.md)"]
    for n, page in enumerate(load(WORK / part / "reading.json")):
        folio = ROMAN[n] if is_front else str(n + 1)
        name = page["title"]
        lines.append(f'<a id="p-{folio}"></a>\n\n## {folio if folio != "cover" else "封面"}　{name}' if folio != "cover"
                     else '<a id="p-cover"></a>\n\n## 封面')
        if is_front and n == 0:
            lines.extend(["![联合署名封面](../../brand/cosd/print-v0.13/cover-preview.png)",
                          "**2026 中国开源发展报告**　China Open Source Development Report 2026",
                          "共同牵头编制　开放原子国际开源基金会、奇点智能研究院"])
            continue
        if is_front and n == 1:
            lines.extend(load(directory / "foreword.json")["paragraphs"])
            continue
        items = [i for i in page["items"] if 23 < i[2] < 278 and i[3] != name]
        if is_front and n in (2, 3, 4):
            items = sorted(items, key=lambda i: (round(i[2] * 2), i[1]))
        last_y = None
        last_text = False
        in_table = False
        for kind, x, y, value, size, bold in items:
            if not is_front and n == 5 and 75 <= y < 237:
                if not in_table:
                    lines.append(candidate_table())
                    in_table = True
                continue
            if kind == "paragraph":
                lines.append(value)
                last_text = False
            elif last_text and abs(y - last_y) < 1.15:
                if value == "·":
                    continue
                lines[-1] += " · " + value
            else:
                lines.append(f"**{value}**" if bold and size >= 11 and len(value)>2 else value)
                last_text = True
            last_y = y
        if not is_front and n == 4:
            lines.append("[查看图 1-5 的独立矢量原图](figures/figure-1-5.svg)")
        if is_front and n == 15:
            lines.append("[查看随页示例图](figures/gosd-figure-2-1.png)")
    return directory / "manuscript.md", "\n\n".join(lines).strip() + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="Update the tracked Markdown after an intentional content edit")
    args = parser.parse_args()
    for part in ("front", "chapter1"):
        path, body = render(part)
        if args.write:
            path.write_text(body, encoding="utf-8")
        elif not path.exists() or path.read_text(encoding="utf-8") != body:
            raise SystemExit(f"Print source and reading text differ: {path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
