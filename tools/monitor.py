"""Freeze and reproduce a same-calendar-window repository example. Python 3.10+."""

import argparse
import calendar
import csv
import gzip
import hashlib
import io
import json
import os
import tempfile
import urllib.parse
import urllib.request
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
YEAR = 2026
REPO = "apache/doris"
FILES = {"openrank": "openrank.json", "merged": "change_requests_accepted.json"}
BASE = "https://oss.open-digger.cn/github/" + REPO + "/"


def dump(obj):
    return (json.dumps(obj, ensure_ascii=False, indent=2) + "\n").encode()


def csv_bytes(header, rows):
    st = io.StringIO(newline="")
    writer = csv.writer(st, lineterminator="\n")
    writer.writerow(header)
    writer.writerows(rows)
    return st.getvalue().encode()


def end_of_window(year, month):
    return date(year, month, calendar.monthrange(year, month)[1])


def get(url):
    req = urllib.request.Request(
        url, headers={"User-Agent": "COSD-2026-annual-research"}
    )
    with urllib.request.urlopen(req, timeout=40) as response:
        data = response.read()
    return gzip.decompress(data) if data[:2] == b"\x1f\x8b" else data


def sha(data):
    return hashlib.sha256(data).hexdigest()


def search(year, through):
    query = f"repo:{REPO} is:pr is:merged merged:{year}-01-01..{end_of_window(year, through)}"
    return "https://api.github.com/search/issues?" + urllib.parse.urlencode(
        {"q": query, "per_page": 1}
    )


def collect(through):
    inputs = {name: get(BASE + name) for name in FILES.values()}
    measures = []
    for year in (YEAR - 1, YEAR):
        url = search(year, through)
        raw = get(url)
        response = json.loads(raw)
        if response.get("incomplete_results") is not False or not isinstance(
            response.get("total_count"), int
        ):
            raise ValueError("GitHub returned an incomplete count for " + str(year))
        measures.append(
            {
                "year": year,
                "through": through,
                "url": url,
                "incomplete_results": False,
                "total_count": response["total_count"],
                "response_sha256": sha(raw),
            }
        )
    inputs["github-search.json"] = dump(measures)
    return inputs


def fixed(val, places):
    return str(val.quantize(Decimal(places), rounding=ROUND_HALF_UP))


def derive(through, inputs):
    series = {
        key: json.loads(inputs[name], parse_int=Decimal, parse_float=Decimal)
        for key, name in FILES.items()
    }
    check = {row["year"]: row for row in json.loads(inputs["github-search.json"])}
    monthly, rows, means = [], [], []
    for year in (YEAR - 1, YEAR):
        points = []
        for month in range(1, through + 1):
            key = f"{year}-{month:02d}"
            vals = [series[s].get(key) for s in ("openrank", "merged")]
            if any(
                not isinstance(v, Decimal) or not v.is_finite() or v < 0 for v in vals
            ):
                raise ValueError("Missing or invalid monthly observation: " + key)
            score, count = vals
            if count != count.to_integral_value():
                raise ValueError("Non-integer count: " + key)
            monthly.append((key, str(score), str(int(count))))
            points.append((score, count))
        mean = sum(s for s, _ in points) / through
        means.append(mean)
        checkrow = check[year]
        if (
            checkrow["through"] != through
            or checkrow["incomplete_results"] is not False
            or checkrow["url"] != search(year, through)
            or type(checkrow["total_count"]) is not int
            or checkrow["total_count"] < 0
        ):
            raise ValueError("Incomparable GitHub window")
        rows.append(
            {
                "year": year,
                "start": f"{year}-01-01",
                "end": str(end_of_window(year, through)),
                "months": through,
                "openrank_mean": fixed(mean, "0.01"),
                "accepted_events": int(sum(c for _, c in points)),
                "github_merged_prs": checkrow["total_count"],
            }
        )
    if means[0] <= 0:
        raise ValueError("Index needs a positive base")
    idx = fixed(100 * means[1] / means[0], "0.1")
    for row, index in zip(rows, ["100.0", idx]):
        row["osidx_X01"] = index
    table = csv_bytes(rows[0].keys(), [r.values() for r in rows])
    months = csv_bytes(["month", "openrank", "accepted_events"], monthly)
    return rows, {"window.csv": table, "monthly.csv": months}


def default_release():
    return ROOT / json.loads((ROOT / "data/current.json").read_text())["release"]


def verify(rel):
    meta = json.loads((rel / "manifest.json").read_text())
    inputs = {
        n: (rel / n).read_bytes() for n in (*FILES.values(), "github-search.json")
    }
    rows, outputs = derive(meta["through_month"], inputs)
    for name, content in {**inputs, **outputs}.items():
        if sha(content) != meta["sha256"][name] or (rel / name).read_bytes() != content:
            raise ValueError("Snapshot mismatch: " + name)
    if rows != meta["observations"]:
        raise ValueError("Manifest observations inconsistent")
    return meta


def update(through, as_of):
    archive = ROOT / "data/releases"
    archive.mkdir(parents=True, exist_ok=True)
    today = datetime.now(timezone(timedelta(hours=8))).date()
    if not (end_of_window(YEAR, through) < as_of <= today):
        raise ValueError(
            "Use a retrieval date after month end and no later than today (Asia/Shanghai)"
        )
    ident = f"{as_of}-m{through:02d}"
    path = archive / ident
    latest = ROOT / "data/current.json"
    if latest.exists():
        current = json.loads(latest.read_text())
        if through < current["through_month"] or str(as_of) < current["snapshot_date"]:
            raise ValueError("Refusing to move the live edition backward")
    if path.exists():
        meta = verify(path)
        if (meta["through_month"], meta["snapshot_date"]) != (through, str(as_of)):
            raise ValueError("Release identity mismatch")
    else:
        if as_of != today:
            raise ValueError("A new live snapshot must use today’s retrieval date")
        inputs = collect(through)
        rows, outputs = derive(through, inputs)
        meta = {
            "id": ident,
            "scope": "github/" + REPO,
            "snapshot_date": str(as_of),
            "through_month": through,
            "report_year": YEAR,
            "target_period": ["2026-01-01", "2026-12-31"],
            "edition": "编制期观察" if through == 11 else "全年数据复核",
            "base_year": YEAR - 1,
            "sources": {name: BASE + name for name in FILES.values()},
            "reads": "月值只读 YYYY-MM 键；GitHub 两个查询见 github-search.json。",
            "observations": rows,
            "sha256": {n: sha(b) for n, b in {**inputs, **outputs}.items()},
        }
        with tempfile.TemporaryDirectory(dir=archive) as td:
            stage = Path(td) / "frozen"
            stage.mkdir()
            for name, data in {
                **inputs,
                **outputs,
                "manifest.json": dump(meta),
            }.items():
                (stage / name).write_bytes(data)
            verify(stage)
            stage.rename(path)
    pointer = {
        "report_year": YEAR,
        "target_start": "2026-01-01",
        "target_end": "2026-12-31",
        "current_start": "2026-01-01",
        "current_end": str(end_of_window(YEAR, through)),
        "through_month": through,
        "snapshot_date": str(as_of),
        "edition": meta["edition"],
        "release": str(path.relative_to(ROOT)),
        "national_series": "全国系列逐项另审覆盖与质量。",
    }
    with tempfile.NamedTemporaryFile(dir=latest.parent, delete=False) as out:
        out.write(dump(pointer))
        tmp = out.name
    os.replace(tmp, latest)
    return ident


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="command", required=True)
    u = sub.add_parser("update")
    u.add_argument("--through", type=int, choices=(11, 12), required=True)
    u.add_argument(
        "--as-of",
        type=date.fromisoformat,
        default=datetime.now(timezone(timedelta(hours=8))).date(),
    )
    v = sub.add_parser("verify")
    v.add_argument("--release", type=Path)
    args = p.parse_args()
    if args.command == "update":
        print(update(args.through, args.as_of))
    else:
        release = args.release or default_release()
        m = verify(release)
        print(m["id"], m["scope"], m["observations"])
