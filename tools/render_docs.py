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
        "v0.3 保留 CN-01 至 CN-19 的研究线索，新增 CN-20 作为第一章同窗试算。每条分开列出 COSD 的研究判断、GOSD 或个案的原始证据、改变判断的条件及负责补齐的下一项工作。",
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
        "执行摘要用中国的国家问题开启。共同的观察语言、八大变化及标准页用作国际参照，原图和缩图保留其自身标期，进入中国年度榜的数据全部重取。",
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
        "## 首节评审顺序",
        "",
        "第一章先审 1.1 中国发起的国际项目与国家监测样例。后续依次为 COSO 2.1 参与、COSR 3.1 地区、COSL 4.1 智能体、COSA 5.1 模型供给与开放条件、6.1 中国关键判断。3.3 单设开放原子专题，保留有明确原期的历史合组榜与项目治理证据，年度结果另算。",
        "",
        "[第一章策划](../chapters/01/README.md) · [主张地图](claims-map.md)",
    ]
    write("migration.md", lines)
    lines = [
        "# 第六章 · 判断、前瞻与政策行动",
        "",
        "6.1 以国内证据筛选十二个研究判断。6.2 把前瞻写成可验证的方向。6.3 列出十项带有责任主体、观测量、交付与复测安排的政策。自然年榜与大样本未冻结的条目在基线栏保留待核状态。",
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
    lines += ["", "## 6.2 十项可复测前瞻", ""]
    lines += table(
        ["编号", "方向", "指标", "窗口", "检验"],
        [
            (f["id"], f["title"], f["metrics"], f["window"], f["test"])
            for f in read("outlook.json")
        ],
    )
    lines += ["", "## 6.3 十项行动", ""]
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
        ["行动", "主张", "前瞻"], [(p["id"], p["claims"], p["outlook"]) for p in pol]
    )
    write("policy-agenda.md", lines)
    lines = [
        "# 来源与版本",
        "",
        "S01–S43 沿用 v0.2 的原始证据目录。原资料给出的「主期」或「期后」相对于 GOSD，COSD 的年度归属另在主张卡中登记。S44 起为本轮核对的机构、数据和章节材料。",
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
