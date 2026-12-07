# 重新生成卷首与第一章

本目录对应编制基线 v0.4。卷首 v0.13 为 16 页，第一章 v0.3 为 8 页。[文件名、页次、书签及原送审件的 SHA-256](opening-baseline.json)

从仓库根目录执行下列命令。环境需要 Python 3.10 或以上、PyMuPDF、Pillow、fontTools、Fontconfig、Inkscape、XeLaTeX（fontspec、graphicx、tikz、xcolor、geometry），以及 Noto Sans CJK SC、Noto Serif CJK SC、Noto Serif Display 和 Liberation Serif。构建从已安装的中日韩字体提取并嵌入简体中文字体。

```sh
python tools/check_baseline.py
python tools/build_opening.py
python tools/check_opening.py --print
python tools/render_opening_text.py
```

两份 PDF 生成在 `build/opening/review/front-v0.13.pdf` 和 `build/opening/review/chapter1-v0.3.pdf`，单独送审。排版正文、图件、月表与书签均随仓库提供，构建可离线运行。封面使用两家机构的官方矢量标识。

默认构建用已归档的高清图再现卷首 xv 的 GOSD 读图示例及第一章第 2 页的设备证书。持有两份原始 PDF 时，可以在这两处嵌入原页，保留原页的文字层与矢量细节。程序先核对两份原件的 SHA-256。

```sh
python tools/build_opening.py --gosd-pdf /path/to/GOSD-v1.12.pdf --certificate-pdf /path/to/OAOH20220900019.pdf
```

修改卷首或第一章文字时，在更新排版原稿并重建后执行 `python tools/render_opening_text.py --write`，同步 GitHub 上的按页读本。修订主张、政策或来源台账后执行 `python tools/render_docs.py`，再运行基线检查。[卷首原稿](../chapters/front-matter/front.py) · [第一章原稿](../chapters/01/chapter.py) · [中文排版前导](opening-preamble.tex)

历史 v0.3 的六页概念样册仍可用 `python tools/build_review.py --out build` 重建，供比对早期 Doris 试写和封面演变。[历史样册排版](review.tex)
