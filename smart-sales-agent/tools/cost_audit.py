#!/usr/bin/env python3
"""
cost_audit.py — Model-cost audit (inspired by OmniRouter's "prove the swap" idea).

Compares what you pay today vs. a cheaper candidate model, per workload line,
and prints a clear recommendation. Standard library only — runs anywhere.

Usage:
  python3 cost_audit.py --demo
  python3 cost_audit.py --demo --format html --out report.html
  python3 cost_audit.py usage.csv                 # markdown report to stdout
  python3 cost_audit.py usage.csv --format json --out report.json

CSV columns (per row):
  model, requests, input_tokens, output_tokens,
  price_in_per_1m, price_out_per_1m,          # what you pay today ($ per 1M tokens)
  alt_model, alt_price_in_per_1m, alt_price_out_per_1m   # candidate cheaper model
"""
import argparse
import csv
import html
import io
import json
import sys

DEMO_CSV = """\
model,requests,input_tokens,output_tokens,price_in_per_1m,price_out_per_1m,alt_model,alt_price_in_per_1m,alt_price_out_per_1m
expensive-chat,120000,900,350,3.00,15.00,cheap-chat,0.30,1.20
expensive-chat,30000,4000,800,3.00,15.00,cheap-chat,0.30,1.20
mid-reasoning,8000,2500,1200,5.00,25.00,mid-fast,1.25,5.00
"""


def money(x: float) -> str:
    return f"${x:,.2f}"


def analyse(rows):
    out = []
    total_now = total_alt = 0.0
    for r in rows:
        req = float(r["requests"])
        tin = float(r["input_tokens"]) * req
        tout = float(r["output_tokens"]) * req
        now = tin / 1e6 * float(r["price_in_per_1m"]) + tout / 1e6 * float(r["price_out_per_1m"])
        alt = tin / 1e6 * float(r["alt_price_in_per_1m"]) + tout / 1e6 * float(r["alt_price_out_per_1m"])
        saving = now - alt
        pct = (saving / now * 100) if now else 0.0
        verdict = "بدّل النموذج" if pct >= 20 else ("جرّب على عينة" if pct > 0 else "ابقَ على الحالي")
        out.append({
            "model": r["model"], "alt_model": r.get("alt_model", ""),
            "requests": int(req), "now": now, "alt": alt,
            "saving": saving, "saving_pct": round(pct, 1), "verdict": verdict,
        })
        total_now += now
        total_alt += alt
    total_saving = total_now - total_alt
    total_pct = (total_saving / total_now * 100) if total_now else 0.0
    return out, {"now": total_now, "alt": total_alt, "saving": total_saving,
                 "saving_pct": round(total_pct, 1), "year_saving": total_saving * 12}


def to_markdown(lines, totals):
    md = ["# Model Cost Audit — تقرير تدقيق تكلفة النماذج", "",
          "| النموذج الحالي | البديل الأرخص | الطلبات/شهر | الحالي | البديل | التوفير | النسبة | القرار |",
          "|---|---|---:|---:|---:|---:|---:|---|"]
    for ln in lines:
        md.append(f"| {ln['model']} | {ln['alt_model']} | {ln['requests']:,} | {money(ln['now'])} | "
                  f"{money(ln['alt'])} | {money(ln['saving'])} | {ln['saving_pct']}% | {ln['verdict']} |")
    md += ["",
           f"**المجموع الشهري الآن: {money(totals['now'])}**",
           f"**مع البديل: {money(totals['alt'])}**",
           f"**التوفير الشهري: {money(totals['saving'])} ({totals['saving_pct']}%)**",
           f"**التوفير السنوي التقديري: {money(totals['year_saving'])}**",
           "",
           "> أرقام توضيحية من الأسعار المدخلة بالملف. تحقق من أسعار المزود الحالية،",
           "> ولا تبدّل نموذج إنتاجي قبل اختبار عينة حقيقية من ترافيكك (فكرة OmniRouter: أثبت التبديل قبل ما تسويه).",
           ""]
    return "\n".join(md)


def to_html(lines, totals):
    rows = "\n".join(
        f"<tr><td>{html.escape(ln['model'])}</td><td>{html.escape(ln['alt_model'])}</td>"
        f"<td>{ln['requests']:,}</td><td>{money(ln['now'])}</td><td>{money(ln['alt'])}</td>"
        f"<td>{money(ln['saving'])}</td><td>{ln['saving_pct']}%</td><td>{html.escape(ln['verdict'])}</td></tr>"
        for ln in lines)
    return f"""<!DOCTYPE html>
<html lang="ar" dir="rtl"><head><meta charset="utf-8">
<title>Model Cost Audit</title>
<style>body{{font-family:Tahoma,Arial,sans-serif;background:#0b1220;color:#e8eef7;margin:40px}}
table{{border-collapse:collapse;width:100%}}td,th{{border:1px solid #26334d;padding:8px;text-align:right}}
th{{background:#13203a}}.total{{font-size:1.15rem;margin-top:16px;line-height:1.9}}</style></head>
<body><h1>تقرير تدقيق تكلفة النماذج</h1>
<table><tr><th>النموذج الحالي</th><th>البديل الأرخص</th><th>الطلبات/شهر</th><th>الحالي</th><th>البديل</th><th>التوفير</th><th>النسبة</th><th>القرار</th></tr>
{rows}</table>
<p class="total">المجموع الشهري الآن: {money(totals['now'])}<br>مع البديل: {money(totals['alt'])}<br>
التوفير الشهري: {money(totals['saving'])} ({totals['saving_pct']}%)<br>
التوفير السنوي التقديري: {money(totals['year_saving'])}</p>
<p>أرقام توضيحية من الأسعار المدخلة. تحقق من الأسعار الحالية قبل أي تبديل.</p>
</body></html>"""


def main(argv=None):
    ap = argparse.ArgumentParser(description="Model-cost audit: current model vs cheaper candidate.")
    ap.add_argument("csv_file", nargs="?", help="usage CSV (omit with --demo)")
    ap.add_argument("--demo", action="store_true", help="run on built-in sample data")
    ap.add_argument("--format", choices=["md", "html", "json"], default="md")
    ap.add_argument("--out", help="write report to this file instead of stdout")
    args = ap.parse_args(argv)

    if args.demo:
        rows = list(csv.DictReader(io.StringIO(DEMO_CSV)))
    elif args.csv_file:
        with open(args.csv_file, newline="", encoding="utf-8") as fh:
            rows = list(csv.DictReader(fh))
    else:
        ap.error("give a CSV file or --demo")

    lines, totals = analyse(rows)
    if args.format == "json":
        text = json.dumps({"lines": lines, "totals": totals}, ensure_ascii=False, indent=2)
    elif args.format == "html":
        text = to_html(lines, totals)
    else:
        text = to_markdown(lines, totals)

    if args.out:
        with open(args.out, "w", encoding="utf-8") as fh:
            fh.write(text)
        print(f"report written: {args.out}")
    else:
        print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
