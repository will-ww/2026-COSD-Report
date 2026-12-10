"""Render editorial tables from the annual research register."""

import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def read(name):
    return json.loads((ROOT / "evidence" / name).read_text())


def write(name, lines):
    (ROOT / "docs" / name).write_text("\n".join(lines).rstrip() + "\n")


def table(header, rows):
    def line(values):
        return (
            "| "
            + " | ".join(str(v).replace("|", "/").replace("\n", " ") for v in values)
            + " |"
        )

    return [line(header), line(["---"] * len(header)), *[line(r) for r in rows]]


def run():
    cards = read("claims.json")["claims"]
    lines = [
        "# 中国开源发展报告 · 主张地图",
        "",
        "v0.5 登记 32 条主张。CN-01 至 CN-26 沿用原研究登记，包含历史对照与后续待证问题。CN-27 至 CN-32 补记政策边界、适配目标、国际合作、地方措施、人才评价和投入核验。这些编号对应编制阶段。全书 v1.0 请查[逐页出处](../report/v1.0/reading/sources.md)与[第六章独立的 32 项对照表](../data/editions/v1.0/tables/COSD-Chapter06-32.csv)。",
        "",
    ]
    lines += table(
        ["ID", "章节", "主题", "当前证据"],
        [(c["id"], c["chapter"], c["title"], c["status"]) for c in cards],
    )
    for c in cards:
        refs = "、".join(f"[{k}](sources.md#{k.lower()})" for k in c["sources"])
        lines += [
            "",
            f'<a id="{c["id"].lower()}"></a>',
            f"## {c['id']}　{c['title']}",
            "",
            c["statement"],
            "",
        ]
        lines += table(
            ["核验项", "记录"],
            [
                ("本版状态", c["status"]),
                ("证据类别与原窗", c["reference_type"] + "。" + c["reference_window"]),
                ("原资料的发现", c["reference_evidence"]),
                ("COSD 观察安排", c["annual_window"]),
                ("单位及分母", c["unit_denominator"]),
                (
                    "目标与测量",
                    "、".join(c["osdgs_dimensions"])
                    + " → "
                    + "、".join(c["monitor_ids"]),
                ),
                ("资料", refs),
                ("复核条件", c["countercheck"]),
                ("取证行动", c["action"]),
            ],
        )
    write("claims-map.md", lines)
    lines = [
        "# 全球版到中国版的迁移与逐章职责",
        "",
        "从参与、供给、复用到治理与公共价值，按中国实践重新组织证据。表中原书页码属于全球版。中国版页码、章名和编号以[现行目录](../report/v1.0/README.md)为准。",
        "",
    ]
    with (ROOT / "evidence/migration.csv").open() as f:
        rows = list(csv.DictReader(f))
    lines += table(
        ["单元", "原书页码", "做法", "COSD 安排", "时间处理"],
        [list(r.values()) for r in rows],
    )
    lines += [
        "",
        "## 全书复核路径",
        "",
        "[报告 v1.0](../report/v1.0/README.md)已收录六章。先查[正文和图表依据](../report/v1.0/reading/sources.md)，再以[附录 A](../report/v1.0/reading/a.md)核对口径、以[附录 B](../report/v1.0/reading/b.md)核对复算方法。",
        "",
        "[分章数据](../data/editions/v1.0/chapters/) · [主张地图](claims-map.md)",
    ]
    write("migration.md", lines)
    lines = [
        "# 第六章 · 关键洞察、前瞻预测与政策建议",
        "",
        "精要版评审稿 v1.0 的第 98–112 页。按编号查阅对应书页，详细依据和验证条件见[全表](../data/editions/v1.0/tables/COSD-Chapter06-32.csv)。",
        "",
        "[十二项洞察](../report/v1.0/reading/06.md#p-99) · [十大预测](../report/v1.0/reading/06.md#p-104) · [十大建议](../report/v1.0/reading/06.md#p-108) · [结语](../report/v1.0/reading/06.md#p-112) · [复核跟踪](../data/editions/v1.0/tables/COSD-Chapter06-Followup.csv)",
        "",
    ]
    with (ROOT / "data/editions/v1.0/tables/COSD-Chapter06-32.csv").open(
        encoding="utf-8-sig", newline=""
    ) as f:
        records = list(csv.DictReader(f))
    lines += table(
        ["编号", "性质", "要点", "书页", "复核时点或观察窗口"],
        [(r["编号"], r["性质"], r["要点"],
          f"[{r['书页']}](../report/v1.0/reading/06.md#p-{r['书页']})",
          r["复核时点"] or r["观察时间、基期或首项交付"]) for r in records],
    )
    lines += [
        "",
        "## 历史资料　·　v0.5 编写阶段",
        "",
        "以下保留编写阶段的研究线索。旧编号与 v1.0 的编号分开使用，引用本版请以上表及对应正文为准。",
        "",
        "## 6.1 十二个判断的取证任务",
        "",
    ]
    lines += table(
        ["编号", "判断主题", "当年要查的证据", "主张"],
        [
            (i["id"], i["title"], i["evidence_task"], i["claims"])
            for i in read("insights.json")
        ],
    )
    lines += ["", "## 6.2 十大前瞻预测", "", "逐项明确基期、指标、检验年和可能推翻判断的情形。预测与年度实绩分别登记。现行十项预测见页首对照表。", "", "## 6.3 十大政策建议", ""]
    pol = read("policies.json")
    lines += table(
        ["编号", "责任主体与行动", "指标", "基线状态", "交付", "复测"],
        [
            (
                p["id"],
                p["actor"] + " · " + p["title"],
                p["metrics"],
                p["baseline"],
                p["deliverable"],
                p["followup"],
            )
            for p in pol
        ],
    )
    lines += ["", "### 行动的证据路径", ""]
    lines += table(
        ["行动", "相关主张", "观察量"], [(p["id"], p["claims"], p["metrics"]) for p in pol]
    )
    write("policy-agenda.md", lines)
    lines = [
        "# 来源与版本",
        "",
        "全书 v1.0 见[逐页来源](../report/v1.0/reading/sources.md)与[全书来源表](../data/editions/v1.0/tables/全书逐页来源.csv)。以下 S01–S72 保留历次资料及其观察期。S73–S98 对应编制基线的[26 条政策及国际材料](../chapters/01/policy-index.csv)。另见[卷首证据索引](../chapters/front-matter/data/卷首证据索引.csv)和[第一章来源](../chapters/01/sources.json)。",
        "",
        "GOSD 已批宪法参照 `fff392e957bab9fb6d89d49dea712af47484efaa`，v0.2 底稿核对的 GOSD 工作仓库提交为 `"
        + read("sources.json")["upstream_commit"]
        + "`。COSD 执行本仓库自然年口径。",
        "",
    ]
    for s in read("sources.json")["sources"]:
        lines += [
            f'<a id="{s["id"].lower()}"></a>',
            f"### {s['id']}　{s['title']}",
            "",
            s["window"] + "。" + s["note"],
            "",
            f"[{s['locator']}]({s['url']})" if s["url"] else s["locator"],
            "",
        ]
        if s.get("sha256"):
            lines += ["SHA-256　" + s["sha256"], ""]
    write("sources.md", lines)


if __name__ == "__main__":
    run()
