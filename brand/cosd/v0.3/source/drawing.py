"""Vector primitives shared by editable SVG and positioned Chinese XeLaTeX pages."""

from pathlib import Path
from functools import lru_cache
from xml.sax.saxutils import escape as xml
from PIL import ImageFont
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
import json, re, subprocess

HERE = Path(__file__).resolve().parent
BRAND = HERE.parent
PROJECT = BRAND.parents[2]
TK = json.loads((HERE / "tokens.json").read_text())
PAL = TK["palette"]
MM = 25.4 / 72


def f(a):
    return f"{a:.4f}".rstrip("0").rstrip(".") or "0"


@lru_cache(None)
def fontloc(face, bold):
    family = {
        "sans": "Noto Sans CJK SC",
        "serif": "Noto Serif CJK SC",
        "word": "Liberation Serif",
    }[face]
    data = (
        subprocess.check_output(
            [
                "fc-match",
                "-f",
                "%{file}\n%{index}",
                family + ":style=" + ("Bold" if bold else "Regular"),
            ]
        )
        .decode()
        .splitlines()
    )
    return (data[0], int(data[1] or 0))


@lru_cache(260)
def pil(face, bold, size):
    path, idx = fontloc(face, bold)
    return ImageFont.truetype(path, round(size * 10), index=idx)


@lru_cache(10000)
def width(s, size, face="sans", bold=False):
    return pil(face, bold, size).getlength(s) * MM / 10


def wrap(s, w, z, face="sans", bold=False):
    words = re.findall("[A-Za-z0-9]+(?:[.,:/_%+–—-][A-Za-z0-9]+)*%?|\\s+|.", s)
    out = []
    line = ""
    for u in words:
        if (
            line
            and width(line + u, z, face, bold) > w * 0.982
            and (u not in "。，、！？；）》」”％）")
        ):
            out.append(line.rstrip())
            line = u.lstrip()
        else:
            line += u
    if line.strip():
        out.append(line.rstrip())
    return out


@lru_cache(None)
def tt(face, bold):
    p, i = fontloc(face, bold)
    return TTFont(p, fontNumber=i, lazy=True)


@lru_cache(500)
def outline(face, bold, char):
    t = tt(face, bold)
    glyph = t.getBestCmap().get(ord(char), "space")
    gs = t.getGlyphSet()
    pen = SVGPathPen(gs)
    gs[glyph].draw(pen)
    return (pen.getCommands(), gs[glyph].width, t["head"].unitsPerEm)


class Canvas:
    def __init__(self, w=210, h=297, title="", desc=""):
        self.w, self.h, self.title, self.desc = (w, h, title, desc)
        self.ops = []

    def rect(self, x, y, w, h, c):
        self.poly([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], c)

    def poly(self, pts, c):
        self.ops.append(("poly", pts, c))

    def line(self, x, y, xx, yy, c="rule", lw=0.5, dash=False):
        self.ops.append(("line", [(x, y), (xx, yy)], c, lw, dash))

    def dot(self, x, y, r, c="jade", stroke=None, lw=0.6):
        self.ops.append(("circle", (x, y), r, c, stroke, lw))

    def text(
        self, x, y, s, z=10, c="ink", bold=False, face="sans", anchor="left", limit=None
    ):
        s = str(s)
        if limit:
            while width(s, z, face, bold) > limit and z > 6.5:
                z = round(z - 0.12, 2)
            if width(s, z, face, bold) > limit + 0.2:
                raise ValueError((self.title, s, limit, z))
        self.ops.append(("text", (x, y), s, z, c, bold, face, anchor))

    def para(self, x, y, w, s, z=10.5, step=5.7, c="ink", face="serif", bold=False):
        lines = wrap(s, w, z, face, bold)
        for i, a in enumerate(lines):
            self.text(x, y + i * step, a, z, c, bold, face)
        return y + len(lines) * step

    def svg(self, out, dimensions=None, outlined=False):
        size = dimensions or (self.w, self.h)
        ss = [
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{size[0]}" height="{size[1]}" viewBox="0 0 {self.w} {self.h}" role="img" aria-labelledby="title desc">',
            f'<title id="title">{xml(self.title)}</title><desc id="desc">{xml(self.desc)}</desc>',
        ]
        color = lambda k: "#" + PAL[k]
        for a in self.ops:
            if a[0] == "poly":
                ss.append(
                    '<polygon points="'
                    + " ".join((f(x) + "," + f(y) for x, y in a[1]))
                    + '" fill="'
                    + color(a[2])
                    + '"/>'
                )
            elif a[0] == "line":
                (x, y), (xx, yy) = a[1]
                ss.append(
                    f'<line x1="{f(x)}" y1="{f(y)}" x2="{f(xx)}" y2="{f(yy)}" stroke="{color(a[2])}" stroke-width="{f(a[3] * MM)}"'
                    + (' stroke-dasharray="1.4 1"' if a[4] else "")
                    + "/>"
                )
            elif a[0] == "circle":
                x, y = a[1]
                ss.append(
                    f'''<circle cx="{f(x)}" cy="{f(y)}" r="{f(a[2])}" fill="{(color(a[3]) if a[3] else "none")}"'''
                    + (
                        f' stroke="{color(a[4])}" stroke-width="{f(a[5] * MM)}"'
                        if a[4]
                        else ""
                    )
                    + "/>"
                )
            else:
                _, (x, y), s, z, c, bold, face, anc = a
                family = {
                    "sans": TK["type"]["ui"],
                    "serif": TK["type"]["body"],
                    "word": "Liberation Serif",
                }[face]
                if not outlined:
                    ss.append(
                        f'<text xml:space="preserve" x="{f(x)}" y="{f(y)}" font-family="{family}, '
                        + ("sans-serif" if face == "sans" else "serif")
                        + f'''" font-weight="{(700 if bold else 400)}" font-size="{f(z * MM)}" text-anchor="{dict(left="start", center="middle", right="end")[anc]}" fill="{color(c)}">{xml(s)}</text>'''
                    )
                else:
                    g = [outline(face, bold, char) for char in s]
                    adv = sum((v / u * z * MM for _, v, u in g))
                    xx = x - adv * dict(left=0, center=0.5, right=1)[anc]
                    for path, v, u in g:
                        k = z * MM / u
                        if path:
                            ss.append(
                                f'<path d="{path}" fill="{color(c)}" transform="translate({f(xx)} {f(y)}) scale({k:.9f} {-k:.9f})"/>'
                            )
                        xx += v * k
        ss.append("</svg>")
        Path(out).write_text("\n".join(ss) + "\n")
