from pathlib import Path
import json
from xml.etree import ElementTree as ET

import fitz


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
WORK = ROOT / 'build/opening/front'
FOREWORD = json.loads((HERE / 'foreword.json').read_text())
OUT = ROOT / 'build/opening/review' / f"front-v{FOREWORD['version']}.pdf"
EVIDENCE = json.loads((HERE/'data/observations.json').read_text())
TITLES = json.loads((WORK / 'pages.json').read_text())
LINKS = json.loads((WORK / 'links.json').read_text())
SOURCE_LINKS = json.loads((WORK / 'source-links.json').read_text())
TITLE = f"2026 中国开源发展报告｜卷首评审稿 v{FOREWORD['version']}"
SUBJECT = '执行摘要、全球变化与中国洞察、评价依据与政策行动、综合图读法'
AUTHORS = ['开放原子国际开源基金会', '奇点智能研究院']
FOLIOS = ['', 'i', 'ii', 'iii', 'iv', 'v', 'vi', 'vii', 'viii', 'ix', 'x', 'xi', 'xii', 'xiii', 'xiv', 'xv']
OUTLINE = [
    (1, '封面', '封面'), (1, '序言', '序言'), (1, '目录', '目录'),
    (2, '目录（续一）', '目录（续一）'), (2, '目录（续二）', '目录（续二）'),
    (1, '执行摘要', '执行摘要'), (2, '三种观察，三种分布', '三种观察，三种分布'),
    (1, '全球变化与中国洞察', '全球变化（一）'),
    (2, '全球开源的八大变化 01—04｜开发活动、开放资源与参与', '全球变化（一）'),
    (2, '全球开源的八大变化 05—08｜模型、组织与智能体', '全球变化（二）'),
    (2, '中国开源的八大发现 01—04｜城市人才、模型与基金会项目', '中国洞察（一）'),
    (2, '中国开源的八大发现 05—08｜AI 基础软件、模型开放与跨国复用', '中国洞察（二）'),
    (1, '从标准到行动', '标准化基础'),
    (2, '开源评价的标准化基础', '标准化基础'),
    (2, '中国牵头的标准研制与国际合作', '在研进展与国际共建'),
    (2, '一套共同的观察语言', '一套共同的观察语言'),
    (2, '把评价用在下一轮投入上', '行动主张'),
    (1, '如何读懂一页综合图', '如何读懂一页综合图'),
]
BOOKMARKS = [(level, label, TITLES.index(target) + 1) for level, label, target in OUTLINE]
ADDITIONAL_SOURCES = [
    '全球模型前三、发布组织的地域归属｜GOSD v1.12 图 3-18（第 54 页）。智能体排名变化｜同书第 113 页。',
    '开源许可证框架 GB/T 44272—2024｜https://std.samr.gov.cn/gb/search/gbDetailed?id=208E903AB63279F3E06397BE0A0AB2B9',
    'SJ/T 12304—2026｜工信部行业标准公告附件，第 465 项｜https://wap.miit.gov.cn/cms_files/filemanager/1226211233/attach/20268/30c01f53adfe417fb25bf86f4b8a20d0.pdf',
    'IEEE 标准协会｜2026-09-25 标准委员会决议，第 18–19 页｜https://saforms.ieee.org/wp-content/uploads/import/governance/sasb/sasb-2026-25-sept-min.pdf',
    '人工智能物料清单数据格式规范，主要起草单位｜https://std.samr.gov.cn/gb/search/gbDetailed?id=52DF0B1CABF3D2DEE06397BE0A0AD734',
    '人工智能物料清单实施指南，主要起草单位｜https://std.samr.gov.cn/gb/search/gbDetailed?id=52DF0B1CABF5D2DEE06397BE0A0AD734',
    '《信息技术 开源治理》系列团体标准的牵头研制｜开放原子国际开源基金会｜https://www.openatom.org/journalism/detail/jg66bVxzdeem',
    'IEEE P4208，企业治理与评估模型，在研状态、工作组与主席｜https://standards.ieee.org/ieee/4208/12743/',
    'IEEE P4209，项目评价模型，在研状态、工作组与主席｜https://standards.ieee.org/ieee/4209/12744/',
    'IEEE P4210，开源贡献者评估模型，在研状态、工作组与主席｜https://standards.ieee.org/ieee/4210/12745/',
    '中方工作组主席的所属机构｜GOSIM 大会议程与讲者资料｜https://shenzhen2026.gosim.org/speakers/liyun-yang/',
    '第 xii 页｜开源标准工作组｜2026-11-20 第三届开源技术学术论坛，编制组补充材料；《开源之道》2026-11-25 对电子标准院公告的转述｜https://opensourceway.blog/tags/daily/',
    '第 xiii 页｜OSDGs 和 OSDI 的实际应用｜《2026 全球开源发展报告》精要版卷首第 xiv 页、第一章第 1.2–1.3 节｜https://www.x-lab.info/2026-Global-Open-Source-Development-Report/2026/zh/chapters/01/',
    '第 xiii 页｜日内瓦峰会边会发布 GOSD 预览版｜中国科协学会服务中心，2026-07-13｜https://www.castscs.org.cn/lm22/art/2026/art_3f2fa8afbfb27d08a56a20492b39073d.html',
    '第 xiii 页｜共同开发和维护数字公共产品的国际共识｜联合国大会第 79/1 号决议附件一《全球数字契约》第 14 段、第 17 段 (a) 项｜https://mandates.un.org/mandate/A/RES/79/1',
    '第 xv 页｜卷首读图示例所用历史底图｜《2026 全球开源发展报告》精要版 v1.12，第 15 页图 2-1，2025-07 至 2026-06。COSD 正文合稿时更换为本报告图表并核定图号。',
]


def xmp_metadata():
    ns = {'x': 'adobe:ns:meta/', 'rdf': 'http://www.w3.org/1999/02/22-rdf-syntax-ns#',
          'dc': 'http://purl.org/dc/elements/1.1/'}
    for prefix, uri in ns.items():
        ET.register_namespace(prefix, uri)

    def tag(prefix, name):
        return f'{{{ns[prefix]}}}{name}'

    meta = ET.Element(tag('x', 'xmpmeta'))
    rdf = ET.SubElement(meta, tag('rdf', 'RDF'))
    desc = ET.SubElement(rdf, tag('rdf', 'Description'), {tag('rdf', 'about'): ''})
    ET.SubElement(desc, tag('dc', 'format')).text = 'application/pdf'
    sources = [f"序言第{item['paragraph']}段｜{item['title']}｜{item['url']}" for item in FOREWORD['sources']]
    for item in EVIDENCE['references']:
        sources.append('｜'.join(filter(None,[item['title'],item['url'],item.get('sha256')])))
    sources.extend(ADDITIONAL_SOURCES)
    for field, kind, texts in [('title', 'Alt', [TITLE]), ('description', 'Alt', [SUBJECT]),
                               ('creator', 'Seq', AUTHORS), ('language', 'Bag', ['zh-CN']),
                               ('source', 'Bag', sources)]:
        group = ET.SubElement(ET.SubElement(desc, tag('dc', field)), tag('rdf', kind))
        for item in texts:
            li = ET.SubElement(group, tag('rdf', 'li'))
            if kind == 'Alt':
                li.set('{http://www.w3.org/XML/1998/namespace}lang', 'x-default')
            li.text = item
    return ET.tostring(meta, encoding='unicode')


OUT.parent.mkdir(parents=True,exist_ok=True)
with fitz.open(WORK / 'front.pdf') as doc:
    assert len(doc) == len(TITLES) == len(FOLIOS)
    doc.set_metadata({
        'title': TITLE, 'subject': SUBJECT, 'author': '、'.join(AUTHORS),
        'keywords': 'COSD, OSDGs, OSDI, OSIDX, OpenDigger, OpenRank, 中国开源发展报告',
        'creator': 'COSD 报告编写组', 'producer': 'XeLaTeX / PDF',
        'creationDate': 'D:20261207', 'modDate': 'D:20261207',
    })
    doc.set_xml_metadata(xmp_metadata())
    doc.xref_set_key(doc.pdf_catalog(), 'Lang', '(zh-CN)')
    doc.set_page_labels([{'startpage': 0, 'prefix': '', 'style': '', 'firstpagenum': 1},
                         {'startpage': 1, 'prefix': '', 'style': 'r', 'firstpagenum': 1}])
    doc.set_toc(BOOKMARKS, collapse=1)
    for src, rect, dst in LINKS:
        doc[src].insert_link({'kind': fitz.LINK_GOTO, 'from': fitz.Rect(rect), 'page': dst,
                              'to': fitz.Point(0, 0), 'zoom': 0})
    for src, rect, url in SOURCE_LINKS:
        doc[src].insert_link({'kind': fitz.LINK_URI, 'from': fitz.Rect(rect), 'uri': url})
    doc.save(OUT, garbage=4, deflate=True)

with fitz.open(OUT) as doc:
    assert [p.get_label() for p in doc] == FOLIOS
    assert doc.get_toc() == [list(entry) for entry in BOOKMARKS]
    assert all(abs(p.rect.width - 210 * 72 / 25.4) < .2 and
               abs(p.rect.height - 297 * 72 / 25.4) < .2 for p in doc)
    body = doc[1].get_text(clip=fitz.Rect(0, 150, 595, 765), sort=True)
    assert ''.join(body.split()) == ''.join(''.join(FOREWORD['paragraphs']).split())
    actual_links = [(p.number, link['page']) for p in doc for link in p.get_links() if link['kind'] == fitz.LINK_GOTO]
    assert sorted(actual_links) == sorted((src, dst) for src, _, dst in LINKS)
    actual_sources = [(p.number, link['uri']) for p in doc for link in p.get_links() if link['kind'] == fitz.LINK_URI]
    assert sorted(actual_sources) == sorted((src, url) for src, _, url in SOURCE_LINKS)
    assert sum(len(p.get_links()) for p in doc) == len(LINKS) + len(SOURCE_LINKS)
    assert all(src['url'] in doc.get_xml_metadata() for src in FOREWORD['sources'])

print(OUT, OUT.stat().st_size, 'bytes')
print(f'{len(FOLIOS)} A4 pages, {len(BOOKMARKS)} outline entries, {len(LINKS)} contents links, three foreword paragraphs.')
