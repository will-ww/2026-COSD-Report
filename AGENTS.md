# 中国版全书修订入口

本仓库对应《2026 中国开源发展报告》。现行参照为[精要版评审稿 v1.0](report/v1.0/README.md)，共 152 页。先看[报告宪法](docs/report-constitution.md)、[最新评审记录](docs/review-record.md)、[主张地图](docs/claims-map.md)和[材料清单](docs/material-inventory.md)。按[逐页评审要点](docs/review-checklist.md)复核。参阅[全书清单](report/v1.0/manifest.json)和[历史卷首基线](report/opening-baseline.json)。

- 面向政府、国央企和高校负责人，先写清要作的判断和所需证据。政策问题优先引用中国主管部门和原始文件。用通俗语言解释技术，保留指标名、统计期和分母。
- 沿用[三页目录](report/v1.0/reading/front.md#p-iii)，图与解读参照[综合图读法](report/v1.0/reading/front.md#p-xvi)和[第一章](report/v1.0/reading/01.md)。逐页核对[原版面](report/v1.0/pages/)、[出处](report/v1.0/reading/sources.md)及[复算表](data/editions/v1.0/tables/)。第六章按[32 项依据](data/editions/v1.0/tables/COSD-Chapter06-32.csv)核对。主线、章节职责或统计口径的重大改变先提请评审。
- 将政策目标、已发生的行动、实测结果和建议观察量分开。中国年度、全球主期、历史记录、月榜、期后快照及测算值分别标明。保留缺失、未成功和无法归属的记录。
- 编辑时同步正文、数据、图表、来源、目录、跳转、回望和附录。递交时列版次、修改、依据、待核事项和评审问题。PDF 单独送审，仓库保留可编辑源稿和指纹。重建和验证见[操作说明](report/README.md)。

修订前后运行 `python3 tools/check_full.py` 与 `python3 tools/check_baseline.py`。复原版面与早期分章源稿分开维护，旧版记录用于追溯。本次入库不代表机构签发或年度定稿。中国版的调整不改变全球版的宪法和章节设置。
