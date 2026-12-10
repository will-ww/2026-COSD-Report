# 材料与版本清单

## 精要版评审稿 v1.0　·　2026 年 12 月 9 日

| 材料 | 现行入口 | 核对要点 |
|---|---|---|
| 全书 | [逐页目录](../report/v1.0/README.md) · [图文源稿](../report/v1.0/pages/) · [分章文字](../report/v1.0/reading/) | 卷首、六章正文、附录和卷末合计 152 页。实体页序与印刷页码分列。 |
| 证据 | [逐页出处](../report/v1.0/reading/sources.md) · [来源表](../data/editions/v1.0/tables/全书逐页来源.csv) · [书签表](../data/editions/v1.0/tables/页码与书签.csv) | 1,118 条来源记录，750 个不同网址。来源表记录与 PDF 可点击区域分别计数。 |
| 年度复算 | [数据说明](../data/editions/v1.0/说明.md) · [分章资料](../data/editions/v1.0/chapters/) · [复算表](../data/editions/v1.0/tables/) · [补充证据](../data/editions/v1.0/evidence/) | 204 个文件含校验清单，保留统计窗、分母、估算、未知项与复测条件。 |
| 模型评级 | [独立索引](../report/v1.0/README.md#opengauge) · [逐版索引表](../data/editions/v1.0/chapters/05/OpenGauge-889-逐版索引.csv) | 2026 年 11 月 11 日快照，889 个模型版本。发布时间和许可另查模型卡。 |
| 结论与复测 | [中国版第六章](../report/v1.0/reading/06.md) · [32 项依据](../data/editions/v1.0/tables/COSD-Chapter06-32.csv) · [后续跟踪](../data/editions/v1.0/tables/COSD-Chapter06-Followup.csv) | 中国版以本次正文和 32 项对照表为准。早期政策议程与全球版资料保留供对读。 |
| 提交与校验 | [版本清单](../report/v1.0/manifest.json) · [重建说明](../report/README.md) · [评审记录](review-record.md) | 两份送审原件单独保管。按 SHA-256 识别原件，重建件用于复核。 |

## 历史归档　·　卷首及第一章

**工作基线 v0.5　·　2026 年 12 月 9 日**　[印刷清单](../report/opening-baseline.json)登记卷首及第一章 v0.9.4 送审件的文件名、SHA-256、页数、导航和待核事项。[编制宪法](report-constitution.md)与[逐页清单](review-checklist.md)供后续修订。

| 资料 | 历史版本与查阅路径 | 使用边界 |
|---|---|---|
| 卷首 | [封面及 i–xvi](../chapters/front-matter/README.md) · [逐页文字](../chapters/front-matter/manuscript.md) · [序言与机构角色](../chapters/front-matter/foreword.json) | 17 个物理页面，含编委会预留页。全书目录供后续协同。 |
| 卷首图表 | [证据索引](../chapters/front-matter/data/卷首证据索引.csv) · [八项全球变化](../chapters/front-matter/data/annual-source.json) · [观察数据](../chapters/front-matter/data/observations.json) · [复算](../chapters/front-matter/data/recalculation.json) | 分列全球比较、平台年报、国内月榜、定日快照与全年测算。 |
| 第一章 | [三节九页](../chapters/01/README.md) · [逐页文字](../chapters/01/manuscript.md) · [可编辑图文排版](../chapters/01/chapter.py) | 章首页 1，1.1 为 2–3，1.2 为 4–5，1.3 为 6–9。第 9 页兼作回望与预告。 |
| 第 4 页 | [版式与图 1-3](../chapters/01/figures/page-04.png) · [主张 CN-29](claims-map.md#cn-29) · [五份讲话及组织文件](sources.md#s92) | 讲话归属、协定状态、培训承诺与实际成果分列。数字公共品标准改写见[许可说明](../chapters/01/README.md)。 |
| 政策与标准 | [26 条原文索引](../chapters/01/policy-index.csv) · [页脚引用](../chapters/01/page-sources.json) · [技术与政策来源](../chapters/01/sources.json) · [来源登记](sources.md) | 2026 年 12 月 9 日核对。政策工具、目标与实绩分列。 |
| 观察与试算 | [29 项候选指标](../chapters/01/data/OSDI_29_candidates.csv) · [18 项观察量](../data/osdi-dictionary.csv) · [十维对应](../data/osdi-crosswalk.csv) · [月度原值](../chapters/01/data/OpenHarmony_OSIDX_example.csv) · [模型派生](../chapters/01/data/model-flows-2026-09-13.csv) | 保留[复算参数](../chapters/01/data/reproduction.json)及[29 个问题](../chapters/01/data/indicator-questions.json)。不外推单仓、定日或有限可识别样本。 |
| 版式与图件 | [印刷封面](../brand/cosd/print-v0.9.4/cover.svg) · [机构原标](../brand/partners/) · [读图示例](../chapters/front-matter/figures/cosd-figure-2-3.svg) · [证书](../chapters/01/figures/OAOH20220900019.jpg) | 中国版全书第 14 页图 2-3 和 2022 年模组历史证书。重建可选校验原件。 |
| 历史对照 | [原基线提交](https://github.com/will-ww/2026-COSD-Report/tree/93091ddf54a17cb401e72c2e9f77fc3ec5a7ebe8) · [Doris 试写](../chapters/01/01-open-cooperation.md) · [早期预测备忘](../evidence/history/v0.3-outlook.json) | 旧卷首 v0.13、第一章 v0.3、旧图 2-1 和早期研究卡保留追溯。该批资料的页码以 v0.9.4 为准。 |

[重建及复核](../report/README.md) · [评审记录](review-record.md) · [主张与证据](claims-map.md)

## GOSD 方法的版本依据

全球版沿用 2026-11-04 确认的编制原则。此次按权威工作仓库的固定版本核对方法、章节职责与审定范围，可从[已批宪法](https://github.com/will-ww/2026-GOSD-Report/blob/fff392e957bab9fb6d89d49dea712af47484efaa/docs/report-constitution.md)、[主张地图](https://github.com/will-ww/2026-GOSD-Report/blob/8a3679057e20a2e5bfe2a737d71e6a622f9d9064/docs/claims-map.md)、[材料清单](https://github.com/will-ww/2026-GOSD-Report/blob/8a3679057e20a2e5bfe2a737d71e6a622f9d9064/docs/material-inventory.md)、[第一章评审记录](https://github.com/will-ww/2026-GOSD-Report/blob/8a3679057e20a2e5bfe2a737d71e6a622f9d9064/docs/reviews/2026-11-04-chapter1-v1.2.md)回溯。数据和插图分别使用来源目录所列的观察版本。
