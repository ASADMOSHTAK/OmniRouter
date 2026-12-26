#!/usr/bin/env python3
"""
pricing_calculator.py — Price your SmartSales service from real costs.

Estimates your monthly LLM cost for serving one client, then suggests a
monthly service price at your target margin. Standard library only.

Usage:
  python3 pricing_calculator.py                                  # worked example
  python3 pricing_calculator.py --conversations 3000 --margin 0.6
  python3 pricing_calculator.py --conversations 500 --in-tokens 1500 --price-in 0.3
"""
import argparse


def main(argv=None):
    ap = argparse.ArgumentParser(description="Suggest a monthly service price from LLM costs + margin.")
    ap.add_argument("--conversations", type=float, default=2000, help="conversations/month for one client")
    ap.add_argument("--in-tokens", type=float, default=800, help="avg input tokens per conversation")
    ap.add_argument("--out-tokens", type=float, default=300, help="avg output tokens per conversation")
    ap.add_argument("--price-in", type=float, default=0.30, help="$ per 1M input tokens (your model)")
    ap.add_argument("--price-out", type=float, default=1.20, help="$ per 1M output tokens (your model)")
    ap.add_argument("--margin", type=float, default=0.6, help="target gross margin, e.g. 0.6 = 60%")
    ap.add_argument("--setup-hours", type=float, default=4, help="one-time setup hours")
    ap.add_argument("--hourly-rate", type=float, default=15, help="your $/hour (setup + monthly support)")
    ap.add_argument("--support-hours", type=float, default=2, help="your monthly support/review hours per client")
    args = ap.parse_args(argv)

    if not (0 <= args.margin < 1):
        ap.error("--margin must be in [0, 1)")

    llm_cost = args.conversations * (
        args.in_tokens / 1e6 * args.price_in + args.out_tokens / 1e6 * args.price_out)
    time_cost = args.support_hours * args.hourly_rate
    monthly_cost = llm_cost + time_cost
    suggested = monthly_cost / (1 - args.margin) if args.margin < 1 else monthly_cost
    setup_fee = args.setup_hours * args.hourly_rate

    print("=== SmartSales pricing suggestion (illustrative) ===")
    print(f"conversations/month        : {args.conversations:,.0f}")
    print(f"avg tokens (in/out)        : {args.in_tokens:,.0f} / {args.out_tokens:,.0f}")
    print(f"model price $/1M (in/out)  : ${args.price_in} / ${args.price_out}")
    print(f"your monthly LLM cost      : ${llm_cost:,.2f}")
    print(f"your monthly time cost     : ${time_cost:,.2f}  ({args.support_hours}h x ${args.hourly_rate}/h)")
    print(f"your total monthly cost    : ${monthly_cost:,.2f}")
    print(f"target margin              : {args.margin * 100:.0f}%")
    print(f"suggested monthly price    : ${suggested:,.2f}  (round it to a clean number)")
    print(f"suggested one-time setup   : ${setup_fee:,.2f}  ({args.setup_hours}h x ${args.hourly_rate}/h)")
    print()
    print("Reminder: this is arithmetic on YOUR inputs — check real usage after week 1")
    print("with tools/cost_audit.py and adjust. Never promise a client a fixed outcome.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
