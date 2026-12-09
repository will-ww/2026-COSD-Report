# 卷首　·　精要版评审稿 v0.9.4

[按印刷顺序阅读全文](manuscript.md) · [第一章](../01/README.md) · [编制宪法](../../docs/report-constitution.md)

| 印刷页 | 内容与作用 |
|---|---|
| [封面](manuscript.md#p-cover) · [i](manuscript.md#p-i) · [ii](manuscript.md#p-ii) | 联合署名、评审标识、序言与编委会预留页。两家分工见[序言原稿](foreword.json)。 |
| [iii](manuscript.md#p-iii) · [iv](manuscript.md#p-iv) · [v](manuscript.md#p-v) | 六章、两附录与卷末。不在本册的页码保留为全书参照，抽印件不生成越界跳转。 |
| [vi](manuscript.md#p-vi) · [vii](manuscript.md#p-vii) | 执行摘要、四个观察视角、开发者和项目的三种分布。 |
| [viii](manuscript.md#p-viii) · [ix](manuscript.md#p-ix) | 全球开源的八大变化，观察活动、供给、参与和协作网络。 |
| [x](manuscript.md#p-x) · [xi](manuscript.md#p-xi) | 中国开源的八个切面，追踪城市、机构、项目和模型复用。 |
| [xii](manuscript.md#p-xii) · [xiii](manuscript.md#p-xiii) | 已发布标准与在研项目分别列示。 |
| [xiv](manuscript.md#p-xiv) · [xv](manuscript.md#p-xv) | 从指标试算到公共投入的分类开放，衔接第一章。 |
| [xvi](manuscript.md#p-xvi) | 如何读懂一页综合图。使用中国版[全书第 14 页图 2-3](figures/cosd-figure-2-3.svg)，交代基准、净补充与合计。 |

[卷首证据索引](data/卷首证据索引.csv) · [原始观察](data/observations.json) · [趋势依据](data/annual-source.json) · [复算结果](data/recalculation.json) · [政策出处](../01/policy-index.csv)

[版式源稿](plates.py)负责封面、vii、xii、xiii、xvi。[序言和目录](opening.py)负责 i–v。[年度观察](front.py)负责 vi、viii–xi 和 xiv。xv 与第一章共享[政策来源及排版](../01/chapter.py)。[页面合成](finalize.py)使用[导航记录](../../report/opening-navigation.json)。改动目录时同时检查[共用章名及节次](../../report/book.py)。
