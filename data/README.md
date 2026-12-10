# COSD 开放数据与自然年换数

精要版评审稿 v1.0 的 [204 个随稿文件](editions/v1.0/说明.md)与[逐页来源](editions/v1.0/tables/全书逐页来源.csv)按 12 月 9 日送审件归档。[复核步骤](../report/README.md)包括第五章的模型样本和附录 B 的同窗指数。下文介绍早期监测样表与换数方法。

[监测样表指针](current.json)记录报告年度、实际观测截止日、提取日期和冻结目录。该指针记录早期 Doris 样表的 1—11 月窗口。现行第一章的 [OpenHarmony 文档仓六个月原值](../chapters/01/data/OpenHarmony_OSIDX_example.csv) 采用两个年份各自的 9—11 月，其实际窗口独立标注。2026 年 12 月仍在进行中。

| 文件 | 含义 |
| --- | --- |
| [OSDI 中国指标字典](osdi-dictionary.csv) · [全球映射](osdi-crosswalk.csv) | 18 个中国观察量和 29 项全球候选指标之间的关系。准备状态逐项指定 |
| [OSIDX 指数定义](osidx-definitions.json) | 指数 X01 的原始指标、实体、基期、算法、精度及适用范围 |
| [2026-12-07 冻结说明](releases/2026-12-07-m11/manifest.json) · [窗口表](releases/2026-12-07-m11/window.csv) · [逐月表](releases/2026-12-07-m11/monthly.csv) | 历史对照 GitHub/apache/doris。原始月表、两次 GitHub 查询、校验值、观察窗与计算结果在同一目录 |
| [GOSD 参照摘录](reference/gosd-observations.csv) | 所有 `主期`、`期后` 以 GOSD 原口径为准。该目录不参与 COSD 当前计算 |

在仓库根目录运行下列命令可离线核验公开样表。支持 Python 3.10 及以上。

```sh
python tools/monitor.py verify
```

2027 年 1 月，当 12 月月键与 GitHub 数据齐备后，运行下列命令。取数日默认为北京时间当天。两个年份的窗口一同延至 12 月 31 日，重新读取源文件以处理历史回补。取数、校验和派生表写在独立发布目录。完整性检查通过后再切换当前指针。缺月、基期为零或检索不完整时保留原指针。

```sh
python tools/monitor.py update --through 12
python tools/monitor.py verify
python tools/check_baseline.py
```

`monitor.py` 自动处理历史 Doris 单仓样本。当前第一章与卷首的复算入口为 `python tools/check_opening.py`。国家参与账号、地区与组织年度榜仍须取得全窗统一标识后的数据。其他样本应按 [各类指标的年末换数表](../docs/national-monitoring.md) 独立核验。定日模型评估保留样本快照，11 月观察保留历史版本。

**English data notes.** `month` uses YYYY-MM. `openrank` is the repository's monthly OpenRank score. `accepted_events` counts accepted change requests recorded by OpenDigger. `github_merged_prs` is GitHub Search’s count of merged pull requests in the stated interval. `osidx_X01` compares equal-weight monthly mean OpenRank with the same months of 2025 (base 100). Compare identical repositories, sources and months. The dataset documents one repository. Partners can reproduce it, document disagreements and contribute independent deployment evidence through a repository issue.

保留上游来源、聚合值和许可说明。机构标识由各权利人提供，使用范围见视觉手册。开展更大范围的数据再分发前逐源确认授权。发现差异可附观察行、版本、查询和复现步骤提交到本仓库 Issues。
