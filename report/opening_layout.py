"""Shared page geometry for the COSD print edition, in millimetres and PostScript points."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "build/opening"
sys.path.insert(0, str(ROOT / "brand/cosd/v0.3/source"))
from drawing import Canvas as VectorCanvas, f, width, wrap

PALETTE = json.loads((ROOT / "brand/cosd/print-v0.13/palette.json").read_text())

def form(s):
    return ''.join(({'%': '\\%', '&': '\\&', '#': '\\#', '_': '\\_', '$': '\\$', '{': '\\{', '}': '\\}', '~': '\\textasciitilde{}', '^': '\\textasciicircum{}', '\\': '\\textbackslash{}'}.get(c, c) for c in str(s)))

def pos(x, y):
    return '\\cosdpos{' + f(x) + '}{' + f(y) + '}'


class Canvas(VectorCanvas):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.reading = []
        self.in_paragraph = False

    def text(self, x, y, s, z=10, c="ink", bold=False, face="sans", anchor="left", limit=None):
        if not self.in_paragraph:
            self.reading.append(("text", x, y, str(s), z, bold))
        return super().text(x, y, s, z, c, bold, face, anchor, limit)

    def para(self, x, y, w, s, z=10.5, step=5.7, c="ink", face="serif", bold=False):
        self.reading.append(("paragraph", x, y, str(s), z, bold))
        self.in_paragraph = True
        try:
            return super().para(x, y, w, s, z, step, c, face, bold)
        finally:
            self.in_paragraph = False

    def tex(self):
        s = ['\\cosdpagebegin']
        for a in self.ops:
            if a[0] == 'poly':
                s.append('\\fill[cosd' + a[2] + '] ' + ' -- '.join((pos(x, y) for x, y in a[1])) + ' -- cycle;')
            elif a[0] == 'line':
                s.append('\\draw[cosd' + a[2] + ',line width=' + f(a[3]) + 'bp' + (',dash pattern=on 1.4mm off 1mm' if a[4] else '') + '] ' + ' -- '.join((pos(x, y) for x, y in a[1])) + ';')
            elif a[0] == 'circle':
                fill = 'cosd' + a[3] if a[3] else 'none'
                stroke = 'cosd' + a[4] if a[4] else 'none'
                s.append('\\path[fill=' + fill + ',draw=' + stroke + ',line width=' + f(a[5]) + 'bp] ' + pos(*a[1]) + ' circle[radius=' + f(a[2]) + 'mm];')
            else:
                _, (x, y), txt, z, c, bold, face, anc = a
                s.append('\\node[inner sep=0pt,outer sep=0pt,anchor=' + {'left': 'base west', 'center': 'base', 'right': 'base east'}[anc] + '] at ' + pos(x, y) + '{' + dict(serif='\\rmfamily', sans='\\sffamily', word='\\cosdwordface')[face] + ('\\bfseries' if bold else '\\mdseries') + '\\fontsize{' + f(z) + 'bp}{' + f(z * 1.25) + 'bp}\\selectfont\\color{cosd' + c + '}' + form(txt) + '};')
        return '\n'.join(s + ['\\cosdpageend']) + '\n'



def preamble():
    base = (ROOT / "report/opening-preamble.tex").read_text()
    return base + "\n".join(r"\definecolor{cosd" + name + r"}{HTML}{" + value + "}" for name, value in PALETTE.items()) + "\n"


def write_reading(pages, path):
    content = [{"title": p.title, "items": p.reading} for p in pages]
    path.write_text(json.dumps(content, ensure_ascii=False), encoding="utf-8")
