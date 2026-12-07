"""COSD editorial identity and editable publication templates."""

from copy import deepcopy
from xml.etree import ElementTree as ET
from drawing import BRAND, Canvas, PAL

ASSET = BRAND / "assets"
TEMPLATE = BRAND / "templates"
# All contours are open-page silhouettes. The square uses its own optical margin.
LEAVES = (
    ((0, 9), (5, 11), (10.4, 27), (6.1, 25.4)),
    ((5.8, 3.5), (11.4, 5.9), (15, 27.4), (11.2, 29.2)),
    ((13.2, 4.2), (23, 1.4), (21.7, 22.4), (16.5, 27.3)),
)
SEAL = ((24.7, 0), (30, 0), (30, 5.3), (24.7, 5.3))


def symbol(c, x, y, size, color="jade", seal="red"):
    scale = size / 30
    for polygon, key in [(leaf, color) for leaf in LEAVES] + [(SEAL, seal)]:
        c.poly([(x + a * scale, y + b * scale) for a, b in polygon], key)


def signature(mode="light"):
    colors = {
        "light": ("jade", "red", "ink"),
        "dark": ("pale", "pink", "white"),
        "mono": ("mono", "mono", "mono"),
        "reverse": ("white", "white", "white"),
    }
    main, red, letters = colors[mode]
    c = Canvas(
        96,
        26,
        "COSD 开卷中英组合",
        "不对称墨色书叶及一方朱记，右侧为 COSD、中国开源发展报告及英文名称。",
    )
    symbol(c, 1, 2.5, 21.5, main, red)
    c.text(27, 11, "COSD", 30, letters, True, "word")
    c.text(27.4, 17.4, "中国开源发展报告", 11.8, letters, True)
    c.text(27.4, 22.3, "CHINA OPEN SOURCE DEVELOPMENT REPORT", 8.0, letters)
    return c


SVG = "http://www.w3.org/2000/svg"
ET.register_namespace("", SVG)
PARTNERS = BRAND.parents[1] / "partners"


def nested(file, x, y, w, h, label, slot):
    src = deepcopy(ET.parse(file).getroot())
    src.set("x", str(x))
    src.set("y", str(y))
    src.set("width", str(w))
    src.set("height", str(h))
    src.set("aria-label", label)
    src.set("data-slot", slot)
    # The supplied geometry and native colours are preserved inside the placement viewport.
    for element in src.iter():
        if (
            element.tag in (f"{{{SVG}}}title", f"{{{SVG}}}desc")
            and "id" in element.attrib
        ):
            element.set("id", slot + "-" + element.get("id"))
    if src.get("aria-labelledby"):
        src.set(
            "aria-labelledby",
            " ".join(slot + "-" + k for k in src.get("aria-labelledby").split()),
        )
    return ET.tostring(src, encoding="unicode")


def title(s, x, y, z, fill="ink", family="Noto Sans CJK SC", weight=400, extra=""):
    from html import escape

    return f'<text x="{x}" y="{y}" font-family="{family}" font-size="{z}" font-weight="{weight}" fill="#{PAL[fill]}" {extra}>{escape(s)}</text>'


def cover():
    col = lambda k: "#" + PAL[k]
    marks = nested(
        ASSET / "lockup-light.svg", 16, 9, 63, 17, "COSD 中国开源发展报告", "cosd"
    )
    marks += nested(
        PARTNERS / "openatom.svg",
        18,
        252.6,
        79,
        13.43,
        "开放原子国际开源基金会",
        "lead-1",
    )
    marks += nested(
        PARTNERS / "singularity.svg", 115, 252.6, 70, 14.22, "奇点智能研究院", "lead-2"
    )
    # The three printed planes share a fold but have individually clipped engraving.
    leafpaths = [
        "M12 139 L46 144 L102 220 L77 209 Z",
        "M52 130 L89 137 L110 213 L102 220 Z",
        "M99 140 L152 125 L138 190 L111 213 Z",
    ]
    defs = "".join(
        f'<clipPath id="leaf{i}"><path d="{d}"/></clipPath>'
        for i, d in enumerate(leafpaths)
    )
    art = ""
    for i, (d, shade) in enumerate(zip(leafpaths, [col("red"), "#395e54", "#23463f"])):
        art += f'<path d="{d}" fill="{shade}"/>'
        lines = "".join(
            f'<path d="M{x} 121 L{x + 57} 229"/>' for x in range(-58, 195, 3 + i)
        )
        art += f'<g clip-path="url(#leaf{i})" stroke="#e9f0df" stroke-width=".24" opacity=".68">{lines}</g>'
    text = "".join(
        [
            title(
                "2026",
                191,
                22,
                8.2,
                "red",
                "Liberation Serif",
                700,
                'text-anchor="end"',
            ),
            title("中国开源", 16, 61, 15.6, "ink", "Noto Serif CJK SC", 700),
            title("发展报告", 16, 82, 15.6, "ink", "Noto Serif CJK SC", 700),
            title("从中国贡献到全球共创", 17, 100, 6.1, "jade", "Noto Serif CJK SC"),
            title("China Open Source Development Report", 17, 111, 4.0, "muted"),
            title("共同牵头编制", 18, 243, 4.1, "jade", "Noto Sans CJK SC", 700),
            title(
                "JOINTLY LED BY",
                191,
                243,
                2.8,
                "muted",
                "Noto Sans CJK SC",
                400,
                'text-anchor="end" letter-spacing=".45"',
            ),
            title("年度报告  /  ANNUAL REPORT", 17, 286, 3.0, "muted"),
            title(
                "COSD  2026",
                192,
                286,
                3.25,
                "jade",
                "Liberation Serif",
                700,
                'text-anchor="end"',
            ),
        ]
    )
    svg = f'<svg xmlns="{SVG}" width="210mm" height="297mm" viewBox="0 0 210 297" role="img" aria-labelledby="title desc"><title id="title">2026 中国开源发展报告</title><desc id="desc">三枚深绿书叶与朱记。封面下方从左到右为开放原子国际开源基金会、奇点智能研究院官方标识。</desc><defs>{defs}</defs><rect width="210" height="297" fill="{col("paper")}"/><rect x="17" y="31.5" width="176" height=".3" fill="{col("rule")}"/><rect x="17" y="31.2" width="14" height=".8" fill="{col("red")}"/><rect x="0" y="126" width="210" height="95" fill="#e7ede2"/>{art}<rect x="156" y="125" width="11" height="11" fill="{col("red")}"/><rect x="0" y="226" width="210" height="71" fill="white"/><path d="M17 278 L193 278" fill="none" stroke="{col("rule")}" stroke-width=".3"/>{marks}{text}</svg>'
    (TEMPLATE / "cover.svg").write_text(svg + "\n")


def secondary():
    c = Canvas(
        160,
        90,
        "COSD 横屏 · 开源发展怎样度量",
        "方向、测量和指数三层，适用于国内与国际联合研讨。",
    )
    c.rect(0, 0, 160, 90, "paper")
    symbol(c, 7, 6, 8)
    c.text(19, 11, "COSD   /   2026", 9, "jade", True)
    c.text(7, 32, "同一个发展问题，怎样逐年追踪？", 20, "ink", True, "serif")
    for i, (code, word, body) in enumerate(
        [
            ("OSDGs", "发展目标", "希望看到什么改变"),
            ("OSDI", "原始测量", "对象、时间与证据"),
            ("OSIDX", "指数与监测", "基期、开放数据和复算"),
        ]
    ):
        x = 7 + i * 49
        c.line(x, 43, x + 44, 43, "red" if i == 2 else "jade", 1.2)
        c.text(x, 55, code, 16, "red" if i == 2 else "jade", True, "word")
        c.text(x, 65, word, 11, "ink", True)
        c.text(x, 75, body, 8.9, "muted")
    c.svg(TEMPLATE / "slide.svg", (1600, 900))
    c = Canvas(
        135,
        180,
        "COSD 竖版 · 全球协作",
        "从中国发起项目的历史，追踪今天的上游维护与共同发布。",
    )
    c.rect(0, 0, 135, 180, "deep")
    symbol(c, 9, 8, 10, "pale", "pink")
    c.text(25, 15, "COSD   /   2026", 10, "pale", True)
    c.text(9, 46, "从中国发起，", 23, "white", True, "serif")
    c.text(9, 63, "到共同维护", 23, "white", True, "serif")
    c.text(9, 82, "Apache Doris", 17, "pink", True, "word")
    for i, (yr, label) in enumerate(
        [
            ("2017", "项目开放源码"),
            ("2018", "进入 Apache 孵化器"),
            ("2022", "成为 Apache 顶级项目"),
        ]
    ):
        y = 100 + i * 16
        c.line(9, y - 5, 126, y - 5, "pale", 0.45)
        c.text(9, y + 2, yr, 11, "pale", True)
        c.text(37, y + 2, label, 11, "white")
    c.text(9, 157, "中国开源发展报告   ·   第一章", 9, "white", True)
    c.text(9, 168, "项目沿革据 Apache 软件基金会，2022 年 6 月。", 7.8, "pale")
    c.svg(TEMPLATE / "poster.svg", (1080, 1440))


def generate():
    for mode, colors in {
        "light": ("jade", "red"),
        "dark": ("pale", "pink"),
        "mono": ("mono", "mono"),
        "reverse": ("white", "white"),
    }.items():
        c = Canvas(40, 40, "开卷标识 · " + mode, "三枚开放书叶与独立方印")
        symbol(c, 5, 5, 30, *colors)
        c.svg(ASSET / f"mark-{mode}.svg", (240, 240))
        sig = signature(mode)
        sig.svg(ASSET / f"lockup-{mode}.svg", (576, 156), outlined=True)
        sig.svg(ASSET / f"lockup-{mode}-editable.svg", (576, 156))
    cover()
    secondary()
    (TEMPLATE / "tokens.css").write_text(
        ":root {\n" + "".join(f"  --cosd-{k}: #{v};\n" for k, v in PAL.items()) + "}\n"
    )
    (TEMPLATE / "cosd-colors.tex").write_text(
        "".join(
            "\\definecolor{cosd" + k + "}{HTML}{" + v + "}\n" for k, v in PAL.items()
        )
    )


if __name__ == "__main__":
    generate()
