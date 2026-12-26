#!/usr/bin/env python3
"""
simple_price.py — The 2-question price estimator. No token math in your face.

Pick how many conversations you get per month and whether your current
model is expensive / mid / cheap. It prints 4 plain lines: your cost now,
cost with a cheap model, and yearly saving. Arabic output, stdlib only.

Assumption (same as the website calculator): one conversation is a short
question + answer, estimated at 800 input + 300 output tokens.
Price tiers are typical market prices per 1M tokens [input, output].

Usage:
  python3 simple_price.py --demo
  python3 simple_price.py --conversations 2000 --type expensive
  python3 simple_price.py --conversations 10000 --type mid
"""
import argparse

# $ per 1M tokens [input, output] — typical market tiers, not a quote.
PRICES = {
    "expensive": (3.0, 15.0),   # big strong models
    "mid": (1.25, 5.0),         # balanced
    "cheap": (0.30, 1.20),      # light/fast models
}
IN_TOKENS = 800    # assumed per conversation (short Q+A)
OUT_TOKENS = 300


def monthly_cost(conversations, tier):
    pin, pout = PRICES[tier]
    return conversations * (IN_TOKENS / 1e6 * pin + OUT_TOKENS / 1e6 * pout)


def calculate(conversations, tier):
    now = monthly_cost(conversations, tier)
    alt = monthly_cost(conversations, "cheap")
    saving_month = max(now - alt, 0.0)
    return {
        "conversations": conversations,
        "tier": tier,
        "now": now,
        "alt": alt,
        "saving_month": saving_month,
        "saving_year": saving_month * 12,
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description="Simple 2-question cost estimator (Arabic output).")
    ap.add_argument("--conversations", type=float, default=2000,
                    help="محادثاتك بالشهر (default 2000)")
    ap.add_argument("--type", choices=["expensive", "mid", "cheap"], default="expensive",
                    help="نوع نموذجك الحالي: expensive=غالي mid=متوسط cheap=رخيص")
    ap.add_argument("--demo", action="store_true", help="run the default example")
    args = ap.parse_args(argv)

    r = calculate(args.conversations, args.type)
    print("=== حسابك ببساطة ===")
    print(f"محادثاتك بالشهر: {r['conversations']:,.0f}")
    print(f"تكلفتك هسه تقريباً: ${r['now']:,.2f} بالشهر")
    print(f"مع نموذج أرخص: ${r['alt']:,.2f} بالشهر")
    if args.type == "cheap":
        print("أنت أصلاً على نموذج رخيص — ممتاز، كلفة تشغيلك قليلة.")
    else:
        print(f"توفيرك بالسنة تقريباً: ${r['saving_year']:,.2f}")
        print("(جرّب على عيّنة من أسئلتك الحقيقية قبل ما تبدّل النموذج.)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
