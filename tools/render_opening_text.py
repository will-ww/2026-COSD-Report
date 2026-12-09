"""Regenerate both reading editions directly from the same text runs used by the print source."""
from pathlib import Path
import argparse, json, re

ROOT=Path(__file__).resolve().parents[1]
WORK=ROOT/'build/opening'
ROMAN='cover i ii iii iv v vi vii viii ix x xi xii xiii xiv xv xvi'.split()
def load(p):
    return json.loads(p.read_text())
def candidate_table():
    lines=['| 观察维度 | 候选指标 | 要回答的问题 | 用途 | SDG 参照 |','|---|---|---|---|---|']
    for item in load(ROOT/'chapters/01/data/indicator-questions.json').values():
        role={'核':'核心','诊':'诊断','驱':'驱动'}[item['use']]
        cols=[item['dimension']+' '+item['dimension_name'],item['candidate'],item['print_question'],role,item['sdg_research_reference']]
        lines.append('| '+' | '.join(cols)+' |')
    return '\n'.join(lines)
def read_pages():
    pages={r['key']:r for r in load(WORK/'src/reading.json')}
    for k,page in zip(['cover','f7','f12','f13','f16'],load(WORK/'front/reading.json'),strict=True):
        for item in page['items']:
            item[1]*=72/25.4
            item[2]*=72/25.4
        pages[k]=page
    return pages
def build(pages,front):
    title='卷首' if front else '第一章　从开放协作到公共价值'
    target='front-matter' if front else '01'
    lines=['# '+title+' · v0.9.4','文字与图中读数按印刷页编号整理。图形、空间关系与版式以排版源稿为准。[页次与来源](README.md)']
    for k in (['cover']+['f'+str(i) for i in range(1,17)] if front else range(1,10)):
        p=pages[k]
        folio=('cover' if k=='cover' else ROMAN[int(k[1:])]) if front else str(k)
        name=p['title']
        lines.append(f'<a id="p-{folio}"></a>\n\n## '+('封面' if k=='cover' else folio+'　'+name))
        if k=='cover':
            lines+=['![封面](../../brand/cosd/print-v0.9.4/cover-preview.png)','**2026 中国开源发展报告**　China Open Source Development Report 2026','（精要版・评审稿）','开放原子国际开源基金会　奇点智能研究院']
            continue
        if k=='f2':
            lines.append('本页为编委会预留，名单待填。')
            continue
        if k==4:
            lines.append('[图 1-3 及本页版式](figures/page-04.png) · [讲话、主席声明、协定与批准决定](policy-index.csv)')
        if k==3:lines.append('[证书图　OAOH20220900019](figures/OAOH20220900019.jpg)')
        if k=='f16':lines.append('[缩图原页　全书第 14 页图 2-3](figures/cosd-figure-2-3.svg)')
        items=[item for item in p['items'] if 63<item[2]<790 and item[3] not in [name,'2026 中国开源发展报告','CHINA OPEN SOURCE DEVELOPMENT REPORT','COSD']]
        if k in ['f3','f4','f5']:items.sort(key=lambda t:(round(t[2]/2),t[1]))
        last=None
        inserted=False
        for typ,x,y,value,size,strong in items:
            if k==7 and 197<=y<677:
                if not inserted:lines.append(candidate_table());inserted=True
                last=None
                continue
            if typ=='paragraph':
                lines.append(value);last=None
            elif last is not None and abs(last-y)<2.2:
                if value!='·':lines[-1]+=' · '+value
            elif lines and last is not None and not strong and y>last and y-last<19 and len(lines[-1])>12 and lines[-1][-1] in '，、与的了地和从及':
                lines[-1]+=value
            else:
                lines.append('**'+value+'**' if strong and size>=10.3 and len(value)>1 else value)
            if typ!='paragraph':last=y
    return ROOT/'chapters'/target/'manuscript.md','\n\n'.join(lines).strip()+'\n'
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write',action='store_true')
    args=parser.parse_args()
    pages=read_pages()
    for front in (True,False):
        path,content=build(pages,front)
        if args.write:path.write_text(content)
        if path.read_text()!=content:raise ValueError(str(path)+' differs from print source')
        print(path.relative_to(ROOT),len(content))

