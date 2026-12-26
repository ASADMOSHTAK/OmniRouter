#!/usr/bin/env python3
"""
score_leads.py — Rank local-business leads by who to contact first.

Standard library only. Input CSV columns (missing columns count as 0):
  name, phone, has_whatsapp (0/1), rating (e.g. 4.5), reviews (count),
  has_website (0/1), city

Score (0–100): WhatsApp reach matters most for a sales agent service,
then reputation signals, then gaps a service can fix (no website = pitch).

Usage:
  python3 score_leads.py leads.csv              # scored CSV to stdout (sorted)
  python3 score_leads.py leads.csv --out scored.csv
  python3 score_leads.py --demo
"""
import argparse
import csv
import io
import sys

DEMO_CSV = """\
name,phone,has_whatsapp,rating,reviews,has_website,city
مطعم النخلة,07700000001,1,4.6,320,0,البصرة
عيادة الشفاء,07700000002,1,4.9,45,0,البصرة
محل هواتف الخليج,07700000003,0,3.9,12,1,بغداد
صيدلية الأمل,07700000004,1,4.2,900,1,البصرة
"""


def num(v, default=0.0):
    try:
        return float(v)
    except (TypeError, ValueError):
        return default


def score(row):
    s = 0.0
    s += 35 if num(row.get("has_whatsapp")) else 0
    s += min(num(row.get("rating")) * 6, 30)          # 5.0 rating -> 30
    s += min(num(row.get("reviews")) / 20, 20)         # 400+ reviews -> 20
    s += 0 if num(row.get("has_website")) else 15       # no website -> sellable gap
    return round(min(s, 100), 1)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Score and rank leads.")
    ap.add_argument("csv_file", nargs="?")
    ap.add_argument("--demo", action="store_true")
    ap.add_argument("--out")
    args = ap.parse_args(argv)

    if args.demo:
        rows = list(csv.DictReader(io.StringIO(DEMO_CSV)))
    elif args.csv_file:
        with open(args.csv_file, newline="", encoding="utf-8") as fh:
            rows = list(csv.DictReader(fh))
    else:
        ap.error("give a CSV file or --demo")

    for r in rows:
        r["score"] = score(r)
    rows.sort(key=lambda r: r["score"], reverse=True)

    fields = list(rows[0].keys()) if rows else []
    if "score" not in fields:
        fields.append("score")
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=fields)
    w.writeheader()
    w.writerows(rows)
    text = buf.getvalue()

    if args.out:
        with open(args.out, "w", encoding="utf-8", newline="") as fh:
            fh.write(text)
        print(f"scored leads written: {args.out} ({len(rows)} leads)")
    else:
        print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
