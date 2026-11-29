"""Check one imported year of XAUUSD M1 data and write audits/<year>.md.
Usage: python3 tools/audit_year.py <year> [source description]"""
import csv, glob, os, sys, datetime as dt

def load(path):
    rows = []
    with open(path, newline="") as f:
        for r in csv.reader(f):
            try: rows.append((int(r[0]), float(r[1]), float(r[2]), float(r[3]), float(r[4])))
            except (ValueError, IndexError): pass
    return rows

def audit(root, year):
    res = {"months": [], "problems": []}
    for m in range(1, 13):
        files = {s: os.path.join(root, "xauusd", "m1", s, str(year), f"xauusd_{s}_m1_{year}_{m:02d}.csv") for s in ("bid", "ask")}
        if not all(os.path.exists(p) for p in files.values()):
            continue
        data = {s: load(p) for s, p in files.items()}
        start = int(dt.datetime(year, m, 1, tzinfo=dt.timezone.utc).timestamp() * 1000)
        end = int(dt.datetime(year + (m == 12), m % 12 + 1, 1, tzinfo=dt.timezone.utc).timestamp() * 1000)
        info = {"month": m, "rows": {s: len(d) for s, d in data.items()}}
        for s, d in data.items():
            ts = [r[0] for r in d]
            if ts != sorted(ts) or len(set(ts)) != len(ts): res["problems"].append(f"{m:02d} {s}: timestamps not sorted/unique")
            if d and (ts[0] < start or ts[-1] >= end): res["problems"].append(f"{m:02d} {s}: rows outside the month")
            if any(t % 60000 for t in ts): res["problems"].append(f"{m:02d} {s}: timestamps not on the minute")
            bad = sum(1 for _, o, h, l, c in d if not (l <= min(o, c) and h >= max(o, c) and l > 0))
            if bad: res["problems"].append(f"{m:02d} {s}: {bad} candles with impossible OHLC")
            gaps = [(b - a) // 60000 for a, b in zip(ts, ts[1:]) if b - a > 60000]
            info[f"{s}_max_gap_min"] = max(gaps, default=0)
        bid = {r[0]: r for r in data["bid"]}
        pairs = [(bid[r[0]], r) for r in data["ask"] if r[0] in bid]
        crossed = sum(1 for b, a in pairs if a[4] < b[4])
        spreads = sorted(a[4] - b[4] for b, a in pairs)
        info["matched"] = len(pairs)
        info["crossed"] = crossed
        info["median_spread"] = round(spreads[len(spreads) // 2], 3) if spreads else None
        if data["bid"] and len(pairs) < 0.99 * len(data["bid"]): res["problems"].append(f"{m:02d}: bid/ask timestamps don't line up")
        if crossed > 0.001 * max(len(pairs), 1): res["problems"].append(f"{m:02d}: {crossed} minutes where ask closed below bid")
        res["months"].append(info)
    return res

def write_note(root, year, res, source):
    lines = [f"# {year} import audit", "", f"- Source: {source}", f"- Months present: {len(res['months'])}/12", ""]
    lines += ["| Month | Bid rows | Ask rows | Matched | Ask<bid | Median spread | Longest gap bid (min) |", "|---|---:|---:|---:|---:|---:|---:|"]
    for i in res["months"]:
        lines.append(f"| {i['month']:02d} | {i['rows']['bid']} | {i['rows']['ask']} | {i['matched']} | {i['crossed']} | {i['median_spread']} | {i['bid_max_gap_min']} |")
    lines += ["", "## Result", "PASS: no problems found." if not res["problems"] else "PROBLEMS:"] + [f"- {p}" for p in res["problems"]]
    lines += ["", "Gaps over a few minutes are expected for weekends and market holidays."]
    os.makedirs(os.path.join(root, "audits"), exist_ok=True)
    with open(os.path.join(root, "audits", f"{year}.md"), "w") as f: f.write("\n".join(lines) + "\n")

if __name__ == "__main__":
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    y = int(sys.argv[1]); src = sys.argv[2] if len(sys.argv) > 2 else "unknown"
    r = audit(root, y); write_note(root, y, r, src)
    print(f"{y}: {len(r['months'])} months, problems: {len(r['problems'])}"); [print("  " + p) for p in r["problems"][:10]]
