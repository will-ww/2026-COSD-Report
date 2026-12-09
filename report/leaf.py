"""Typeset the COSD front matter and first chapter as selectable, editable XeLaTeX / TikZ."""
from pathlib import Path
from functools import lru_cache
from fontTools.ttLib import TTFont
from urllib.parse import quote
import json
import re

HERE = Path(__file__).resolve().parent
PAGES, HOT = {}, {}
COLORS = {"ink":"1F2C2A","deep":"173C37","green":"385C50","teal":"45807B",
          "red":"A53229","bright":"BF0002","muted":"53645F","taupe":"776B59",
          "rule":"CBD4CA","light":"DFEAE2","pale":"EFF4EF","paper":"F8F7F1",
          "rose":"F6E8E3","neutral":"B8C7BC","gold":"A57031","white":"FFFFFF",
          "cream":"E9EEE7","softwhite":"C8D8CF"}
def esc(s):
    return str(s).replace("\\","\\textbackslash{}").translate(str.maketrans({"%":r"\%","&":r"\&","_":r"\_","#":r"\#","$":r"\$"}))
@lru_cache(maxsize=8)
def metrics(family,bold):
    font=TTFont(f"/usr/share/fonts/opentype/noto/Noto{family}CJK-{'Bold' if bold else 'Regular'}.ttc",fontNumber=2,lazy=True)
    cmap=font.getBestCmap(); widths=font["hmtx"].metrics
    return {k:widths[v][0]/font["head"].unitsPerEm for k,v in cmap.items()}
def width(s,sz,family="Sans",bold=False):
    weights=metrics(family,bold)
    return sum(weights.get(ord(c),1.) for c in s)*sz
def breaks(s,sz,maxw,family="Sans",bold=False):
    tokens=re.findall(r"[A-Za-z0-9][A-Za-z0-9.,+%_/\-–]*|[ \t]+|.",s)
    lines=[]; line=""
    for t in tokens:
        if line and width(line+t,sz,family,bold)>maxw*.993:
            if t[0] in "。；，、？！：）】》％%":
                last=line[-1]; line=line[:-1].rstrip()
                lines.append(line); line=last+t
            elif line[-1] in "（《【“":
                last=line[-1];lines.append(line[:-1].rstrip());line=last+t.lstrip()
            else:
                lines.append(line.rstrip());line=t.lstrip()
        else:line+=t
    if line.strip():lines.append(line.strip())
    return lines

PRE=r"""\documentclass{article}
\usepackage[paperwidth=210mm,paperheight=297mm,margin=0pt]{geometry}
\usepackage{fontspec,graphicx,tikz,xcolor}
\defaultfontfeatures{Ligatures=NoCommon}
\setmainfont[Path=/usr/share/fonts/opentype/noto/,BoldFont={NotoSerifCJK-Bold.ttc},FontIndex=2,BoldFeatures={FontIndex=2}]{NotoSerifCJK-Regular.ttc}
\setsansfont[Path=/usr/share/fonts/opentype/noto/,BoldFont={NotoSansCJK-Bold.ttc},FontIndex=2,BoldFeatures={FontIndex=2}]{NotoSansCJK-Regular.ttc}
\newfontfamily\wordface{Liberation Serif}
\pagestyle{empty}
\setlength{\parindent}{0pt}
\newcommand{\ptat}[2]{([xshift=#1bp,yshift=-#2bp]current page.north west)}
\XeTeXlinebreaklocale "zh"
"""
PRE+="".join(r"\definecolor{C%s}{HTML}{%s}"%(k,v)+"\n" for k,v in COLORS.items())
def xy(x,y):return r"\ptat{%.3f}{%.3f}"%(x,y)
class Page:
    def __init__(self,n):
        self.n=n;self.raw=[];self.links=[];self.items=[];self.title=""
        PAGES[n]=self;HOT[n]=self.links
    def text(self,x,y,s,size=10,col="ink",bold=False,fam="Sans",align="west",fit=None):
        s=str(s)
        if fit:
            natural=width(s,size,"Serif" if fam=="Word" else fam,bold)
            if natural>fit:size*=fit/natural
        if not getattr(self,"in_paragraph",False):self.items.append(("text",x,y,s,round(size,2),bold))
        famcode={"Sans":r"\sffamily","Serif":r"\rmfamily","Word":r"\wordface"}[fam]
        anchor="base" if align=="center" else "base "+align
        self.raw.append(r"\node[inner sep=0pt,outer sep=0pt,anchor=%s] at %s {%s%s\fontsize{%.3fbp}{%.3fbp}\selectfont\color{C%s}%s};"%(anchor,xy(x,y),famcode,r"\bfseries" if bold else r"\mdseries",size,size*1.25,col,esc(s)))
        return width(s,size,"Serif" if fam=="Word" else fam,bold)
    def para(self,x,y,w,s,size=10.5,step=16,col="ink",fam="Serif",bold=False):
        lines=breaks(s,size,w,fam,bold)
        self.items.append(("paragraph",x,y,s,size,bold))
        self.in_paragraph=True
        for j,line in enumerate(lines):self.text(x,y+j*step,line,size,col,bold,fam)
        self.in_paragraph=False
        return y+(len(lines)-1)*step
    def rule(self,x1,y1,x2,y2,col="rule",lw=.55):
        self.raw.append(r"\draw[color=C%s,line width=%.2fbp] %s -- %s;"%(col,lw,xy(x1,y1),xy(x2,y2)))
    def box(self,x,y,w,h,col):
        self.raw.append(r"\fill[C%s] %s rectangle %s;"%(col,xy(x,y),xy(x+w,y+h)))
    def circle(self,x,y,r,col):
        self.raw.append(r"\fill[C%s] %s circle[radius=%.3fbp];"%(col,xy(x,y),r))
    def polygon(self,pts,col):
        self.raw.append(r"\fill[C%s] "%col+" -- ".join(xy(x,y) for x,y in pts)+" -- cycle;")
    def link(self,rect,dest):
        self.links.append([list(map(float,rect)),dest])
    def tex(self):
        return "\\null\\begin{tikzpicture}[remember picture,overlay]\n"+"\n".join(self.raw)+"\n\\end{tikzpicture}\n"
