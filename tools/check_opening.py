"""Verify the opening's archived data, reading files and optionally the rebuilt print editions."""
import argparse, hashlib, re, math
import csv
import json
from decimal import Decimal
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
FRONT = ROOT / "chapters/front-matter"
CHAPTER = ROOT / "chapters/01"
MANIFEST = ROOT / "report/opening-baseline.json"


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def check_sources():
    manifest = read(MANIFEST)
    observed = read(FRONT / "data/observations.json")
    findings = observed["china_findings"]
    require(observed["cutoff"] == "2026-11-30" and manifest["baseline"] == "0.5", "Edition or observation window")
    for part, folder in [("front", FRONT), ("chapter1", CHAPTER)]:
        info = manifest["parts"][part]
        sources = info["source"] if isinstance(info["source"], list) else [info["source"]]
        for source in sources: require((ROOT / source.split("#")[0]).is_file(), source)
        require((folder / "manuscript.md").read_text().count('<a id="p-') == info["pages"], part + " reading pages")

    table = rows(CHAPTER / "data/OSDI_29_candidates.csv")
    catalog = read(CHAPTER / "data/gosd-osdi-candidates.json")
    expected = [(d["id"], i["name"]) for g in catalog["groups"]
                for d in g["dimensions"] for i in d["indicators"]]
    require(len(table) == 29 and [(r["dimension"], r["candidate"]) for r in table] == expected, "Candidate table")
    cross = rows(ROOT / "data/osdi-crosswalk.csv")
    clean = lambda v: "".join(v.split())
    listed = [(d["dimension"], clean(name)) for d in cross for name in d["original_candidates"].split("、")]
    require(listed == [(d, clean(n)) for d, n in expected], "Dimension crosswalk")

    rank = read(CHAPTER / "data/atomgit-openharmony-docs-openrank.json")
    sample = rows(CHAPTER / "data/OpenHarmony_OSIDX_example.csv")
    require([r["source_month"] for r in sample] ==
            [f"{year}-{month}" for year in (2025, 2026) for month in ("09", "10", "11")], "Comparable window")
    vals = []
    for row in sample:
        v = Decimal(row["openrank"])
        require(v == Decimal(str(rank[row["source_month"]])) and row["repository"] == "openharmony/docs"
                and row["platform"] == "AtomGit", "OpenRank source value")
        vals.append(v)
    index = (sum(vals[3:]) * 100 / sum(vals[:3])).quantize(Decimal("0.1"))
    require(index == Decimal(observed["sep_nov_index"]) == Decimal("136.6"), "OSIDX example")

    flows = rows(CHAPTER / "data/model-flows-2026-09-13.csv")
    model = findings["cross_border"]
    require(sum(int(r["weight"]) for r in flows) == model["known_both_cross_border"] and
            sum(int(r["weight"]) for r in flows if r["source"] == "CN") == model["china_base"],
            "Identifiable cross-border model relations")

    for month in ("1", "2"):
        board = read(FRONT / f"data/foundation-2026{month}.json")["data"]
        scores = {r["id"]: r["openrank"] for r in board}
        for tag, score in findings["foundation"]["monthly"][month].items():
            require(scores[":foundations/" + tag] == score, "Foundation month " + month)
    project = read(FRONT / "data/project-202611.json")["data"]
    for a, b in zip(project, findings["project_board"]["top3"]):
        require(all(a[k] == b[k] for k in ("name", "openrank", "rank", "participants")), "November project board")
    city = findings["city_models"]
    supply = read(FRONT / "data/model-download-evidence.json")
    values = {r["name"]: r["models"]["downloads"] for r in supply["org"]}
    require(supply["national"]["downloads"] == city["model_downloads_cn"] and
            all(values[key] == count for key, count in city["hangzhou_accounts"].items()), "City downloads")

    figure = ET.parse(CHAPTER / "figures/figure-1-5.svg")
    labels = "".join(figure.getroot().itertext())
    require(all(s in labels for s in ("开源项目", "开源标准", "开放生态")), "Figure 1-5 vertices")


    sources=read(CHAPTER/'sources.json')
    policies=read(CHAPTER/'policy.json')
    refs=read(ROOT/'evidence/sources.json')['sources']
    bykey={s["policy_key"]:s["url"] for s in refs if "policy_key" in s}
    index=rows(CHAPTER/'policy-index.csv')
    require(len(index)==len(policies)==manifest['policy_records'],'Policy register')
    for row in index:
        key=row['编号']
        require(policies[key]==[row['文件或来源'],row['核对入口'],row['印刷页'],row['本次采用的内容与适用范围']],key)
        require(sources[key][1]==bykey[key]==row['核对入口'],key)
    require(len(set(bykey[k] for k in ['speech','chair','li','waico','ratify']))==5,'Attribution')
    require(len(read(CHAPTER/'data/indicator-questions.json'))==29,'Indicator wording')
    require(hashlib.sha256((CHAPTER/'figures/OAOH20220900019.jpg').read_bytes()).hexdigest()==manifest['reference_inputs']['certificate']['archived_image_sha256'],'Certificate')
    front=(FRONT/'manuscript.md').read_text()
    chapter=(CHAPTER/'manuscript.md').read_text()
    require(all(t in front for t in ['A-Landscape','H-Landscape','U-Ranking','N-View','O-View','十大前瞻预测','编委会','全球开源的八大变化','中国开源的八个切面']),'Contents')
    require('M-Ranking' not in front and '共同牵头编制' not in front,'Legacy text on cover or contents')
    require(all(t in chapter for t in ['习近平主席','大会主席声明','李强总理','世界人工智能合作组织','5,000','全国人大常委会','M08','M13','M14']),'Policy and measurement')
    require(not any(t in chapter for t in ['教室','二手房','黄埔','学校怎样','一堂课']),'Retired example')
    require(len(read(ROOT/'report/opening-navigation.json')['bookmarks'])==manifest['bookmarks'],'Bookmarks')

def check_print(path,archived=False):
    import fitz
    from collections import Counter
    m=read(MANIFEST)
    nav=read(ROOT/'report/opening-navigation.json')
    if archived:require(hashlib.sha256(path.read_bytes()).hexdigest()==m['reviewed_sha256'],'Review copy fingerprint')
    fitz.TOOLS.set_small_glyph_heights(True)
    with fitz.open(path) as d:
        require(not d.is_repaired and len(d)==m['pages'] and d.get_toc()==nav['bookmarks'],'Book structure')
        require(d.get_page_labels()==nav['labels'],'Folio labels')
        for name in ['OSDI_29_candidates.csv','OpenHarmony_OSIDX_example.csv','osdi-crosswalk.csv','osdi-dictionary.csv','model-flows-2026-09-13.csv','policy-index.csv']:
            source=next(q/name for q in [CHAPTER/'data',ROOT/'data',CHAPTER] if (q/name).exists())
            require(d.embfile_get(name)==source.read_bytes(),name)
        fonts=set()
        links=[]
        for p in d:
            require(abs(p.rect.width-595.28)<.08 and abs(p.rect.height-841.89)<.08,'A4')
            fonts.update(v[0] for v in p.get_fonts() if v[0])
            links.extend(p.get_links())
        for x in fonts:
            fn,ext,typ,data=d.extract_font(x)
            require(data or 'Type3' in typ,fn)
        counts=Counter(r['kind'] for r in links)
        require(counts=={1:m['internal_links'],2:m['source_links']},str(counts))
        require(all(0<=r['page']<len(d) for r in links if r['kind']==1),'Out-of-scope destination')
        urls={r['uri'] for r in links if r['kind']==2}
        require(all(row[1] in urls for row in read(CHAPTER/'policy.json').values()),'Missing policy URL')
        p4=re.sub(r'\s+','',d[20].get_text())
        for term in ['四大全球倡议','联合国可持续发展目标','数字公共品标准','鼓励开源开放、合作共享','大会主席声明指出','协定','5,000','合作伙伴独立维护']:
            require(term in p4,term)
        for j,need in [(0,['精要版','评审稿']),(19,['OAOH20220900019']),(23,['10,943','5,888','2.59%']),(24,['654.66','894.21','136.6']),(25,['M08','M13','M14'])]:
            require(all(t in d[j].get_text() for t in need),j)
        require(all(r['candidate'].replace(' ','') in re.sub(r'\s+','',d[23].get_text()) for r in rows(CHAPTER/'data/OSDI_29_candidates.csv')),'Candidate labels')
        diagrams=read(CHAPTER/'data/geometry.json')
        def spans(p):
            return [s for b in p.get_text('dict',flags=0)['blocks'] for line in b['lines'] for s in line['spans']]
        for a,b,x,y in diagrams['band']:
            for t in [a,b]:
                r=fitz.Rect(next(s['bbox'] for s in spans(d[17]) if s['text'].replace(' ','')==t.replace(' ','')))
                require(abs((r.x0+r.x1)/2-x)<.15,'Statistic centering')
        points=[((v['rect'].x0+v['rect'].x1)/2,(v['rect'].y0+v['rect'].y1)/2) for v in d[18].get_drawings() if v['rect'].x0<280 and 249<v['rect'].y0<470]
        require(len(points)==4 and math.dist([sum(z[i] for z in points[:3])/3 for i in [0,1]],points[3])<.02,'Three-circle center')
        for key,(y1,y2) in (diagrams['dimensions']|diagrams['pillars']).items():
            r=fitz.Rect(next(s['bbox']for s in spans(d[23])if s['text'].startswith(key)and s['origin'][0]<65))
            require(abs((r.y0+r.y1-y1-y2)/2)<1.14,'Indicator table alignment')
        print(f'{len(d)} pages, {len(d.get_toc())} bookmarks, {counts[1]} internal links, {counts[2]} external links, {len(fonts)} embedded font objects')
    if not archived:
        from render_opening_text import build,read_pages
        pages=read_pages()
        for front in [True,False]:
            p,body=build(pages,front)
            require(p.read_text()==body,p)
        for file in ['page-sources','geometry','indicator-questions','reproduction']:
            archived_file=(CHAPTER if file=='page-sources' else CHAPTER/'data')/(file+'.json')
            require(read(archived_file)==read(ROOT/'build/opening/src'/(file+'.json')),file)

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--print',dest='check_pdf',action='store_true')
    ap.add_argument('--review-copy',type=Path,help='Also check the separately held v0.9.4 PDF and its SHA-256')
    args=ap.parse_args()
    check_sources()
    if args.check_pdf:check_print(ROOT/'build/opening/review'/('COSD-opening-v'+read(MANIFEST)['edition']+'.pdf'))
    if args.review_copy:check_print(args.review_copy,archived=True)
    print('Opening sources, policy references, data and selected edition checks passed.')
