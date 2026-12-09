"""Combine five legacy millimetre layouts and 21 live typeset pages with book navigation."""
import json
from pathlib import Path
import fitz

ROOT=Path(__file__).resolve().parents[2]
WORK=ROOT/'build/opening'
NAV=json.loads((ROOT/'report/opening-navigation.json').read_text())
BASE=json.loads((ROOT/'report/opening-baseline.json').read_text())
ORDER=NAV['keys']
IDX={k:i for i,k in enumerate(ORDER)}
def merge():
    d=fitz.open()
    rendered=fitz.open(WORK/'src/opening_review.pdf')
    plates=fitz.open(WORK/'front/front.pdf')
    specs=json.loads((WORK/'src/opening_review.json').read_text())
    index={row['key']:i for i,row in enumerate(specs)}
    extra=['cover','f7','f12','f13','f16']
    assert len(specs)==len(rendered)==21 and len(plates)==len(extra)
    for k in ORDER:
        source,ix=(plates,extra.index(k)) if k in extra else (rendered,index[k])
        d.insert_pdf(source,from_page=ix,to_page=ix,links=False,annots=False)
    for i,k in enumerate(ORDER):
        entries=NAV['retained_links'].get(str(k))
        if entries is None:entries=specs[index[k]]['links']
        p=d[i]
        for bounds,target in entries:
            r=fitz.Rect(bounds)
            if target in IDX and IDX[target]!=i:
                p.insert_link({'kind':fitz.LINK_GOTO,'from':r,'page':IDX[target],'to':fitz.Point(),'zoom':0})
            elif isinstance(target,str) and target.startswith(('https://','http://')):
                p.insert_link({'kind':fitz.LINK_URI,'uri':target,'from':r})
    d.set_toc(NAV['bookmarks'],collapse=2)
    d.set_page_labels(NAV['labels'])
    d.set_metadata({'title':'2026 中国开源发展报告｜卷首及第一章（精要版・评审稿）v'+BASE['edition'],'author':'开放原子国际开源基金会、奇点智能研究院','subject':'封面、卷首 i—xvi、第一章 1—9。按工作基线重建。'})
    for q in sorted((WORK/'src/tables').glob('*.csv'))+[ROOT/'chapters/01/policy-index.csv',ROOT/'report/opening-baseline.json']:
        d.embfile_add(q.name,q.read_bytes(),desc=q.name)
    d.xref_set_key(d.pdf_catalog(),'Lang','(zh-CN)')
    d.xref_set_key(d.pdf_catalog(),'ViewerPreferences','<</DisplayDocTitle true /PrintScaling /None>>')
    out=WORK/'review'/('COSD-opening-v'+BASE['edition']+'.pdf')
    out.parent.mkdir(exist_ok=True,parents=True)
    d.save(out,garbage=3,deflate=True,deflate_fonts=True)
    print(out)
if __name__=='__main__': merge()
