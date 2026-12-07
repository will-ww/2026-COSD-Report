# 卷首 v0.13 · 封面及 i–xv

卷首共 16 页，由开放原子国际开源基金会、奇点智能研究院共同署名。以开源鸿蒙的一次设备适配引入中国开源发展问题，再从全球对照转向中国证据，最后说明评价怎样用于投入与复核。[阅读全文](manuscript.md)

| 印刷页 | 内容 | 阅读问题 |
| --- | --- | --- |
| [封面](manuscript.md#p-cover) · [i](manuscript.md#p-i) | 联合署名与三段序言 | 为什么共同编制这份报告，谁会使用这些证据？ |
| [ii](manuscript.md#p-ii) · [iii](manuscript.md#p-iii) · [iv](manuscript.md#p-iv) | 六章、附录和后记的详细目录 | 从一个政策问题，如何找到对应的章节？ |
| [v](manuscript.md#p-v) · [vi](manuscript.md#p-vi) | 执行摘要；三种观察，三种分布 | 一个项目由中国团队发起，海外开发者参与时，参与、贡献和项目影响各记在哪里？ |
| [vii](manuscript.md#p-vii) · [viii](manuscript.md#p-viii) | 全球开源的八大变化 | 全球协作的规模、供给和影响力发生了哪些变化？ |
| [ix](manuscript.md#p-ix) · [x](manuscript.md#p-x) | 中国开源的八大发现 | 中国城市、基金会、项目和模型分别带来了什么成果？ |
| [xi](manuscript.md#p-xi) · [xii](manuscript.md#p-xii) | 标准化基础；中国牵头的标准研制与国际合作 | 哪些依据已发布，哪些议题正在研制？ |
| [xiii](manuscript.md#p-xiii) · [xiv](manuscript.md#p-xiv) | 一套共同的观察语言；把评价用在下一轮投入上 | 观察量能支持哪些决定，在哪些场合还需使用方验证？ |
| [xv](manuscript.md#p-xv) | 如何读懂一页综合图 | 为什么三个关于中国的数字各有分母？ |

## 八项中国发现如何复核

| 项目 | 来源与统计范围 |
| --- | --- |
| 十城人才 | GOSD 固定十城，2025.07–2026.06。北京期末 971 人、上海净增 118 人、杭州增速 17.4%，分别回答不同问题。 |
| 杭州模型下载 | 2026-10-17 的 Hugging Face 样本。两个可归属杭州的发布账号合计占所观察中国机构下载量的 53.95%，据此判断该样本内的城市位次。 |
| 开放原子与 Apache | 分别核对 [2026 年 1 月](data/foundation-20261.json)与 [2 月基金会榜](data/foundation-20262.json)。2 月开放原子关联项目的月度 OpenRank 高出 262.40 分。 |
| 开源鸿蒙全球项目月榜 | [2026 年 11 月项目榜](data/project-202611.json)。OpenHarmony 居首，OpenRank 5,974.36 分，参与账号 2,724 个。 |
| CANN 新势力项目 | GOSD 的 2025.07–2026.06 新建仓库样本。68 个仓库合计 14,719.47 分，按项目归集居首。 |
| 蚂蚁 InclusionAI | 分别查验模型、训练、推理和智能体的项目；数据集数量使用 2026-10-17 的平台快照。 |
| 中国模型许可开放 | 2026-11-11，OpenGauge 共评 889 个版本。617 个达到较高许可等级，其中中国 354 个。中国同时达到较高许可与训练材料等级的有 56 个。 |
| 中国基座的跨国复用 | 2026-09-13，在双端可定位的 10,943 对跨国直接派生关系中，有 5,888 对以中国基座为起点。 |

[指标、引用与统计窗](data/observations.json) · [模型下载快照摘录](data/model-download-evidence.json) · [序言及引文](foreword.json) · [印刷排版源稿](front.py) · [阅读导航与书签](finalize.py) · [重建方法](../../report/README.md)
