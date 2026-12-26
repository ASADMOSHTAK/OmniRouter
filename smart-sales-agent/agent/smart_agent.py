#!/usr/bin/env python3
"""
smart_agent.py — Offline demo of the SmartSales agent brain.

A rule-based prototype of the customer-facing sales agent: it answers from a
business profile (prices, hours, address, booking), captures leads (name/phone),
and hands off to a human when it does not know. Standard library only, so it
runs anywhere — in production you swap `reply()` for a call to your model
through OmniRoute2 (see ../router/README-router.md) keeping the same profile.

Usage:
  python3 smart_agent.py --business business.example.json --demo
  python3 smart_agent.py --business presets/clinic.json          # interactive chat
  python3 smart_agent.py --business presets/restaurant.json --demo
"""
import argparse
import json
import re
import sys
import unicodedata

PHONE_RE = re.compile(r"(?:\+?964|0)?7\d{8,9}")
NAME_RE = re.compile(r"(?:اسمي|انا)\s+([\u0600-\u06FFA-Za-z]{2,30})")

INTENTS = {
    "greeting": ["سلام", "مرحبا", "هلا", "اهلا", "صباح الخير", "مساء الخير"],
    "price": ["سعر", "اسعار", "بكم", "بيش", "تكلفه", "تكلفة", "عرض"],
    "hours": ["دوام", "ساعات", "مفتوح", "تفتحون", "تغلقون", "وقت العمل", "متى"],
    "location": ["عنوان", "وين", "موقع", "مكانكم", "وين صايرين"],
    "booking": ["حجز", "احجز", "موعد", "اريد احجز", "أريد أحجز", "حجزت"],
    "human": ["موظف", "شخص حقيقي", "بشري", "اتصال", "رقمكم", "اتصل"],
    "thanks": ["شكرا", "شكراً", "ممنون", "مشكور"],
}


def normalize(text: str) -> str:
    text = unicodedata.normalize("NFKC", text or "")
    text = text.replace("ة", "ه").replace("ى", "ي").replace("أ", "ا")
    text = text.replace("إ", "ا").replace("آ", "ا").replace("ؤ", "و").replace("ئ", "ي")
    text = re.sub(r"[\u064B-\u0652]", "", text)  # Arabic diacritics
    text = re.sub(r"[^\w\s\u0600-\u06FF]", " ", text.lower())
    return re.sub(r"\s+", " ", text).strip()


class SmartAgent:
    def __init__(self, profile: dict):
        self.p = profile
        self.lead = {"name": None, "phone": None, "interest": None}
        self.bookings = []

    # ---- helpers ---------------------------------------------------------
    def _services_text(self):
        lines = []
        for s in self.p.get("services", []):
            note = f" — {s['notes']}" if s.get("notes") else ""
            lines.append(f"• {s['name']}: {s['price']}{note}")
        return "\n".join(lines)

    def _capture_lead(self, raw: str):
        m = PHONE_RE.search(raw.replace(" ", ""))
        if m:
            self.lead["phone"] = m.group(0)
        n = NAME_RE.search(raw)
        if n:
            self.lead["name"] = n.group(1).strip()

    def _detect(self, text_n: str):
        for intent, keys in INTENTS.items():
            if any(normalize(k) in text_n for k in keys):
                return intent
        return "unknown"

    # ---- main reply ------------------------------------------------------
    def reply(self, message: str) -> str:
        raw = message or ""
        text = normalize(raw)
        self._capture_lead(raw)
        name = self.p.get("business_name", "النشاط")
        intent = self._detect(text)

        # Direct service question beats generic price intent.
        for s in self.p.get("services", []):
            if normalize(s["name"]) in text and normalize(s["name"]):
                self.lead["interest"] = s["name"]
                note = f" ({s['notes']})" if s.get("notes") else ""
                return f"{s['name']} سعره {s['price']}{note}. تحبون أحجز لكم موعد أو أرسل تفاصيل أكثر؟"

        if intent == "greeting":
            return (f"هلا ومرحباً بكم في {name}! أنا مساعد النشاط، أگدر أجاوب على الأسعار "
                    f"وأوقات الدوام وأجهّز الحجز. شنو تبحثون عنه؟")

        if intent == "price":
            if self.p.get("services"):
                return f"أسعارنا:\n{self._services_text()}\nأي خدمة تهمكم أكثر؟"
            return (f"الأسعار تختلف حسب الطلب. اتصلوا بنا على {self.p.get('phone','')} "
                    f"ونعطيكم سعراً دقيقاً.")

        # Combined hours + location question: answer both halves.
        if any(normalize(k) in text for k in INTENTS["hours"]) and \
           any(normalize(k) in text for k in INTENTS["location"]):
            return (f"ساعات العمل: {self.p.get('hours','غير محددة')}. "
                    f"والعنوان: {self.p.get('address','غير محدد')}.")

        if intent == "hours":
            return f"ساعات العمل: {self.p.get('hours','غير محددة')}."

        if intent == "location":
            return f"عنواننا: {self.p.get('address','غير محدد')}. {self.p.get('delivery_note','')}"

        if intent == "booking":
            self.bookings.append({"interest": self.lead.get("interest"),
                                  "name": self.lead.get("name"), "phone": self.lead.get("phone")})
            if self.lead.get("phone"):
                who = f" {self.lead['name']}" if self.lead.get("name") else ""
                return (f"تم، سجلت طلب الحجز{who}. {self.p.get('booking',{}).get('instructions','')} "
                        f"سنأكد الحجز على رقمكم {self.lead['phone']} قريباً.")
            return (f"أكيد، أگدر أجهّز الحجز. {self.p.get('booking',{}).get('instructions','')} "
                    f"اتركوا رقم هاتفكم هنا حتى نأكد، أو اتصلوا بنا: {self.p.get('phone','')}")

        if intent == "human":
            return (f"تمام، أوصّلكم بموظفنا. الرقم المباشر: {self.p.get('human_contact') or self.p.get('phone','')} "
                    f"ساعات تواصله: {self.p.get('hours','')}. وخليت طلبكم بالملاحظات حتى يعرف يرد عليكم.")

        if intent == "thanks":
            return "العفو، بخدمتكم بأي وقت. شرفتونا في " + name + "."

        # FAQ from profile: require most content words of the question to be
        # present, so a shared word like "عندكم" alone never fires a wrong answer.
        for item in self.p.get("faq", []):
            q_words = [w for w in normalize(item.get("q", "")).split() if len(w) > 3]
            if q_words:
                hits = sum(1 for w in q_words if w in text)
                if hits >= max(2, (len(q_words) + 1) // 2):
                    return str(item.get("a", ""))

        return (f"ما أريد أخترع جواب على هالنقطة حتى لا أضللكم. أگدر أجاوب على: الأسعار، "
                f"أوقات الدوام، العنوان، والحجز. وللاستفسار المباشر اتصلوا بنا: "
                f"{self.p.get('human_contact') or self.p.get('phone','')}")


DEMO_SCRIPT = [
    "السلام عليكم",
    "بكم سعر الكباب العراقي؟",
    "و شنو أسعاركم بصورة عامة؟",
    "متى تفتحون؟ و وين صايرين؟",
    "أريد أحجز طاولة لشخصين باچر بالليل، رقمي 07701234567 واسمي علي",
    "شكراً لكم",
    "عندكم خدمة توصيل لبغداد؟",  # unknown on purpose -> honest handoff, no invention
]


def run_demo(profile: dict):
    agent = SmartAgent(profile)
    print(f"=== SmartSales demo — {profile.get('business_name','')} ===")
    for q in DEMO_SCRIPT:
        print(f"\nالزبون: {q}")
        print(f"المندوب: {agent.reply(q)}")
    print("\n--- Lead captured ---")
    print(json.dumps({"lead": agent.lead, "bookings": agent.bookings},
                     ensure_ascii=False, indent=2))
    return agent


def main(argv=None):
    ap = argparse.ArgumentParser(description="SmartSales offline agent demo (rule-based).")
    ap.add_argument("--business", default="business.example.json", help="business profile JSON")
    ap.add_argument("--demo", action="store_true", help="run the scripted conversation")
    args = ap.parse_args(argv)

    with open(args.business, encoding="utf-8") as fh:
        profile = json.load(fh)

    if args.demo:
        run_demo(profile)
        return 0

    agent = SmartAgent(profile)
    print(f"{profile.get('business_name','')} — اكتب رسالتك (exit للخروج)")
    while True:
        try:
            msg = input("\nالزبون: ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if msg.lower() in {"exit", "quit", "خروج"}:
            break
        if msg:
            print(f"المندوب: {agent.reply(msg)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
