# 2026 中国开源发展报告　·　v1.0 全书复核

[逐页目录](v1.0/README.md) · [送审件指纹](v1.0/manifest.json) · [逐页来源](v1.0/reading/sources.md) · [复算资料](../data/editions/v1.0/说明.md) · [独立索引](v1.0/README.md#opengauge)

精要版评审稿共 152 页。卷首含封面和 i–xvi，正文 1–112，附录及卷末 113–134，最后为封底。电子版另附 37 页 OpenGauge 索引，单独计页。送审原件由编写组单独保管。

## 离线核对

在仓库根目录运行。检查源文件和重建文字稿只需 Python 3.10 或以上版本的标准库。

```bash
python3 tools/check_full.py
python3 tools/check_baseline.py
```

第一项校验逐页文字与 SVG 指纹、书签、内部目标、外链格式、文档跳转、复算资料清单及模型分级。抽算第 91 页的跨国直接派生关系、第 94–95 页的分级样本和第 130 页的文档仓指数。第二项保留对早期主张、政策、方法样表、机构标识与链接的检查。

## 从空目录重建

本次在 Linux 上用 Python、PyMuPDF 1.26.6、Inkscape 1.4 和 XeLaTeX 验证。系统需装有 LaTeX 的 geometry、xcolor 和 graphicx 包，以及 Noto Sans CJK SC、Noto Serif CJK SC、Noto Serif Display 和 Liberation Serif 字体，其中包括常规与粗体字面。先确认 XeLaTeX 可用并已生成格式文件。构建时无须提供旧 PDF 或下载其他数据。

```bash
python3 tools/build_full.py --jobs 4
python3 tools/check_full.py --proofs
```

| 生成文件，位于 `build/full/` | 核对内容 |
|---|---|
| `COSD-v1.0-clean.pdf` | 152 页、183 个书签、无链接和附件 |
| `COSD-v1.0-electronic.pdf` | 正文与清洁版一致，另含 1,067 处内部跳转、1,045 处外链、数据包和独立索引 |
| `OpenGauge-889.pdf` | 37 页、41 个书签、41 处内部跳转和 890 处外链，含 889 个模型版本的模型卡入口 |

拥有原件时还可以执行以下命令，依次传入清洁版与电子版的实际路径。它只读原件，核对 SHA-256、文字、导航和附件。

```bash
python3 tools/check_full.py --proofs --originals "$CLEAN_PDF" "$ELECTRONIC_PDF"
```

## 源文件与复原范围

- [页面图文](v1.0/pages/)由送审清洁版复原，保留逐字横坐标、基线、文字和矢量图形。原图中的位图仍为位图。[导航文件](v1.0/navigation.json)按物理页序保存电子版链接的矩形和目标。[模型索引](v1.0/opengauge/)取自电子版同名附件。初次导入代码见 [import_full.py](../tools/import_full.py)，仅在复现原始导入时使用。其 `--restore` 选项会覆盖版面和导航。
- [分章文字](v1.0/reading/)按版面位置重排，省略重复页眉和页脚，表格位置、颜色与图中关系请回看对应 SVG。空格记录见 [word-spaces.json](v1.0/word-spaces.json)。用 `python3 tools/render_full.py --write` 同步目录、文字和逐页出处。直接改写这些派生文件会在下次生成时被覆盖。
- [数据目录](../data/editions/v1.0/)与电子版原数据包解开后的 204 个文件逐字节一致。原有换行符、文件名、缺失值和勘误表均保留。图标出处见[图标索引](../data/editions/v1.0/evidence/本版图标索引.csv)及 [Lobe Icons 许可](v1.0/Lobe-Icons-LICENSE.txt)。模型能力指数使用 [Epoch AI](https://epoch.ai/eci) 的 [ECI 数据](https://epoch.ai/data/eci_scores.csv)，按 2026 年 12 月 9 日快照筛选并[逐月复算](../data/editions/v1.0/evidence/ECI-逐月复算.csv)，遵循 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。
- [重建程序](../tools/build_full.py)用 Inkscape 处理图层、XeLaTeX 放置可选文字、PyMuPDF 写入书签和链接。第 3 页证书中的阿里巴巴普惠体使用 Noto Sans CJK SC 替代。原稿与重建件可能有字形、图像重采样、抗锯齿、字体子集及元数据差异。原件指纹仅用于原件。文字检查按绘制顺序比较去除空白后的字符，链接检查比较目标与点击区域，不请求第三方网站。

修改内容时另存新版本，保留本次原件哈希和数据清单。若改变行内字数，应同时调整 SVG 的逐字坐标。变更页序时同步目录、书签、引用、导航、逐页来源、附录及复算表。

---

# 历史基线　·　卷首与第一章 v0.9.4

[基线清单](opening-baseline.json)记录本次送审件的 SHA-256、版次、范围和参考件。印刷件单独流转。常规重建只用仓库内的排版、数据与图件，无须下载旧版报告。构建输出写入已忽略的 `build/opening/`。

## 在仓库根目录运行

使用 Python 3.10 以上、PyMuPDF 1.24 以上、fonttools、Pillow、Inkscape、fontconfig、XeLaTeX 及 fontspec、TikZ、geometry、xcolor、graphicx。安装 Noto Sans CJK SC、Noto Serif CJK SC、Noto Serif Display 和 Liberation Serif。Linux 的 TTC 路径为 `/usr/share/fonts/opentype/noto/`，简体中文字面索引为 2。其他安装路径可在 [leaf.py](leaf.py) 中调整。

```bash
python tools/check_baseline.py
python tools/build_opening.py
python tools/check_opening.py --print
```

输出文件为 `build/opening/review/COSD-opening-v0.9.4.pdf`。从空构建目录启动时会先提取中文字面和转换标识。打印检查包括 26 页、33 个书签、120 个内部跳转、145 个外部链接、中文字体嵌入、数据表、政策入口、三处居中和正文与阅读版的一致性。

## 原件与重建件

- 默认使用随库保留的模组证书图和中国版图 2-3 矢量缩图。两处图内的文本检索、字体对象和细部渲染可能与原件不同。可选参数 `--certificate-pdf PATH` 接受[基线清单](opening-baseline.json)登记的原证书或审核用单页。可选参数 `--full-pdf PATH` 从全书 v0.9.2 提取第 14 页替换缩图。两者均校验指纹。
- 独立重建件附六张 CSV 和编制基线清单。送审件另附本轮修订资料包和组版记录。附件、元数据与字体子集有差别。校验外部保留的实际送审原件使用 `python tools/check_opening.py --review-copy PATH`，该检查会比对原件指纹。
- 本次登记的历史参照为 COSD 上一提交与 GOSD 方法基线，见[材料清单](../docs/material-inventory.md)。旧版 `review.tex` 与 `tools/build_review.py` 留作早期试写和字体提取，本版统一从 `tools/build_opening.py` 开始。

## 修订后同步

1. [卷首入口](../chapters/front-matter/README.md)与[第一章入口](../chapters/01/README.md)列出源稿和数据。全书目录、简称、页码与导读放在 [book.py](book.py)。抽印书签、页码段及沿用版面的链接放在[导航清单](opening-navigation.json)。变更目录后同步受影响的标题、页码、跳转与章际引导。
2. 修改主张或证据时，同步 `evidence/` 和相应页脚来源，运行 `python tools/render_docs.py`。保存原始统计期和可识别比例。更新版本前检查年度实测与估算标签。
3. 重建版面后，运行 `python tools/render_opening_text.py --write` 更新两份逐页 Markdown。核对指标问题、图表几何、来源和复算值后再更新对应归档记录。每次送审用实际外发文件另算 SHA-256，勿把重建件指纹当成送审件指纹。
4. 重跑检查，逐页看图、正文、断行、脚注和页间跳转。只提交源稿、证据与核验记录，不提交构建目录、PDF、字体或压缩包。
