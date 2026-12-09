"""Check report links, editorial records, brand originals and the active reporting window."""

import csv
import hashlib
import json
import re
from urllib.parse import unquote, urlsplit
from xml.etree import ElementTree as ET
from monitor import ROOT, default_release, verify


def doc(file):
    return json.loads((ROOT / file).read_text())


def ensure(ok, message):
    if not ok:
        raise ValueError(message)


def keys(rows, n, field="id"):
    result = {r[field] for r in rows}
    ensure(len(rows) == len(result) == n, field + " duplicates or missing records")
    return result


def references(vals, known, owner):
    parts = vals.split() if isinstance(vals, str) else vals
    ensure(
        set(parts) <= known,
        str(owner) + " has unknown references: " + str(set(parts) - known),
    )


def check():
    srcs = {s["id"] for s in doc("evidence/sources.json")["sources"]}
    metrics = doc("data/osdi-dictionary.json")["metrics"]
    mids = keys(metrics, 18)
    with (ROOT / "data/osdi-dictionary.csv").open() as f:
        ensure(list(csv.DictReader(f)) == metrics, "Dictionary CSV/JSON differ")
    with (ROOT / "data/osdi-crosswalk.csv").open() as f:
        dims = list(csv.DictReader(f))
    dimids = keys(dims, 10, "dimension")
    candidates = [v for d in dims for v in d["original_candidates"].split("、")]
    ensure(len(candidates) == len(set(candidates)) == 29, "OSDI candidates")
    for d in dims:
        references(d["china_observations"], mids, d["dimension"])
    for m in metrics:
        references(m["dimensions"], dimids, m["id"])
        references(m["sources"], srcs, m["id"])
        ensure(m["english_name"] and m["annual_status"], m["id"])
    claims = doc("evidence/claims.json")["claims"]
    cids = keys(claims, doc("report/opening-baseline.json")["claims"])
    for c in claims:
        references(c["sources"], srcs, c["id"])
        references(c["monitor_ids"], mids, c["id"])
        references(c["osdgs_dimensions"], dimids, c["id"])
        references(c["depends_on"], cids, c["id"])
        ensure(
            c["reference_window"] and c["annual_window"] and c["countercheck"], c["id"]
        )
    ins = doc("evidence/insights.json")
    ps = doc("evidence/policies.json")
    keys(ins, 12)
    keys(ps, 10)
    for i in ins:
        references(i["claims"], cids, i["id"])
    for p in ps:
        references(p["metrics"], mids, p["id"])
        references(p["claims"], cids, p["id"])
        ensure(
            all(p[a] for a in ("actor", "deliverable", "baseline", "followup")), p["id"]
        )
    lenses = doc("evidence/lenses.json")
    ensure(
        [i["code"] for i in lenses] == ["COSO", "COSR", "COSL", "COSA"], "Lens order"
    )
    for path in [
        *ROOT.glob("*.md"),
        *(ROOT / "docs").glob("*.md"),
        *(ROOT / "chapters").rglob("*.md"),
        *(ROOT / "brand").rglob("*.md"),
        ROOT / "report/README.md",
        ROOT / "data/README.md",
    ]:
        for link in re.findall(r"\[[^\]\n]*\]\(([^)\n]+)\)", path.read_text()):
            ref = urlsplit(link)
            if ref.scheme or ref.netloc:
                continue
            dest = (path.parent / unquote(ref.path)).resolve() if ref.path else path
            ensure(dest.exists(), f"{path.name}: {link}")
            if ref.fragment:
                ensure(
                    f'id="{ref.fragment}"' in dest.read_text(), f"{path.name}: {link}"
                )
    logos = {
        "openatom.svg": "6512161cb9b19c0033490322df95d66eda4c83384bbb461cffe03c5960fab70e",
        "singularity.svg": "de1c75639e83f5c004953a27e36841dad63cf3e352a53b19c43fd39dceb5513f",
    }
    brand = ROOT / "brand/cosd/v0.3"
    cover = ET.parse(brand / "templates/cover.svg").getroot()
    marks = [e for e in cover.iter() if (e.get("data-slot") or "").startswith("lead-")]
    ensure(
        [e.get("aria-label") for e in marks]
        == ["开放原子国际开源基金会", "奇点智能研究院"],
        "Partner order",
    )
    ensure(
        float(marks[0].get("x")) < float(marks[1].get("x"))
        and float(marks[0].get("y")) > 230,
        "Cover placement",
    )
    for name, expected in logos.items():
        ensure(
            hashlib.sha256((ROOT / "brand/partners" / name).read_bytes()).hexdigest()
            == expected,
            name,
        )
    for svg in [*brand.glob("assets/*.svg"), *brand.glob("templates/*.svg")]:
        root = ET.parse(svg).getroot()
        ensure(root.find("{http://www.w3.org/2000/svg}title") is not None, svg.name)
    print_brand = doc("brand/cosd/current.json")
    for field in ("cover", "cover_preview", "print_palette"):
        ensure((ROOT / "brand/cosd" / print_brand[field]).is_file(), field)
    from check_opening import check_sources
    check_sources()
    meta = verify(default_release())
    current = doc("data/current.json")
    ensure(
        current["current_end"] == meta["observations"][1]["end"]
        and current["target_start"] == "2026-01-01"
        and current["target_end"] == "2026-12-31",
        "Time windows",
    )
    print(
        f"Verified {len(claims)} claims, 18 observations, 29 candidates, 12 insights and 10 policy proposals, print sources, links, artwork and the archived snapshot:",
        meta["id"],
    )


if __name__ == "__main__":
    check()
