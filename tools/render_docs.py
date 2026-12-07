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
        "v0.4 记录 26 条研究主张。CN-20 留存原 Doris 对照，CN-21 至 CN-26 记录开源鸿蒙的兼容性与单仓试算、CANN、InclusionAI、杭州模型发布机构和标准协同。每条列明证据、观察窗、分母、复核条件与下一项取证工作。卷首八项中国发现可由[卷首索引](../chapters/front-matter/README.md)逐项查证。",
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
        "执行摘要从开源鸿蒙的设备适配切入。卷首先看全球变化，再用中国城市、基金会、项目和模型的证据逐项对照；共同语言和标准用来解释怎样评价与投入。GOSD 的历史窗口随图保留，COSD 年度榜按自然年取数。",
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
        "本次将第一章 1.1–1.3 的八页评审稿入库。后续各章首节依次为 2.1 活跃地图、3.1 行政区划、4.1 操作系统、5.1 模型供给与贡献、6.1 十二项关键洞察。3.3 单设基金会专题，分别呈现历史合组榜、实际月榜与代表项目的维护责任。",
        "",
        "[第一章正文与数据](../chapters/01/README.md) · [主张地图](claims-map.md)",
    ]
    write("migration.md", lines)
    lines = [
        "# 第六章 · 关键洞察与政策建议",
        "",
        "本章按卷首目录规划为两节。6.1 在前五章中寻找十二项有证据支持的关键洞察。6.2 将十项政策建议逐一对应到责任主体、指标、产出与复核时间。下表为后续写作的取证安排。",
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
    lines += ["", "## 6.2 十大政策建议", ""]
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
        "S01–S43 沿用 v0.2 的原始证据目录。原资料给出的「主期」或「期后」相对于 GOSD，COSD 的年度归属另在主张卡中登记。S44–S53 记录初版机构与方法材料，S54–S72 补入卷首 v0.13 与第一章 v0.3 的产品证书、榜单、标准、模型与活动来源。",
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
