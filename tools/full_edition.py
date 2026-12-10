"""Shared paths and data readers for the complete COSD review edition."""
import csv
import hashlib
import json
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
EDITION = ROOT / "report/v1.0"
DATA = ROOT / "data/editions/v1.0"
BUILD = ROOT / "build/full"
SVG = "{http://www.w3.org/2000/svg}"
PARTS = [
    ("front", "封面与卷首", 1, 17, "封面、i–xvi"),
    ("01", "第一章　从开放协作到公共价值", 18, 26, "1–9"),
    ("02", "第二章　中国开源生态地图", 27, 43, "10–26"),
    ("03", "第三章　中国开源影响力榜", 44, 66, "27–49"),
    ("04", "第四章　中国开源技术与产业全景", 67, 98, "50–81"),
    ("05", "第五章　中国大模型开源与全球协作", 99, 114, "82–97"),
    ("06", "第六章　关键洞察、前瞻预测与政策建议", 115, 129, "98–112"),
    ("guide", "附录查阅指南", 130, 130, "113"),
    ("a", "附录 A　指标体系与数据来源", 131, 142, "114–125"),
    ("b", "附录 B　开源发展监测指标建议与开放数据集", 143, 148, "126–131"),
    ("end", "致谢、后记、版本与引用说明、封底", 149, 152, "132–134、封底"),
]


def require(ok, message):
    if not ok:
        raise ValueError(message)


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def rows(path):
    with (DATA / path).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def page_path(n):
    return EDITION / f"pages/{n:03}.svg"


def manifest():
    return json.loads((EDITION / "manifest.json").read_text(encoding="utf-8"))


def navigation():
    return json.loads((EDITION / "navigation.json").read_text(encoding="utf-8"))


def bookmarks():
    return [[int(r["书签层级"]), r["标题"], int(r["PDF页序"])]
            for r in rows("tables/页码与书签.csv")]


def text_nodes(n):
    return list(ET.parse(page_path(n)).iter(SVG + "text"))


def compact(s):
    return "".join(s.split())


def glyphs(n):
    return compact("".join(t.text or "" for t in text_nodes(n)))


def supplement():
    return json.loads((EDITION / "opengauge/index.json").read_text(encoding="utf-8"))
