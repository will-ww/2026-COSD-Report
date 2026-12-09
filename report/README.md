# 卷首与第一章的印刷源稿　·　v0.9.4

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
