# 中文 LaTeX 评审样章

评审册共六个版面。封面给出两家机构原色标识，第 2 页为全书基线，第 3 页为章节规划，第 4—5 页为 1.1 试样，第 6 页将案例衔接到国家监测与国际合作。第 5 页的月份、折线、比较窗、基期、读数与冻结日期从当前数据版本生成。

需要 Python 3.10+、Pillow、fontTools、PyMuPDF、Fontconfig、Noto Serif/Sans CJK SC、Liberation Serif、Inkscape、XeLaTeX（fontspec、graphicx、fancyhdr、booktabs、tabularx、geometry）。

```sh
python tools/render_docs.py
python tools/monitor.py verify
python tools/build_review.py --out build
python tools/check_baseline.py
```

产物 `build/COSD-review.pdf` 单独送审。开源仓库保留 [章节 LaTeX](review.tex)、[封面原稿](../brand/cosd/v0.3/templates/cover.svg)、[数据图稿](../brand/cosd/v0.3/templates/monitor.svg) 及构建程序。`--figures-only` 可以独立生成封面、图件和首页小图。字体只在本机构建目录中使用。
