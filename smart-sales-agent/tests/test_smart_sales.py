#!/usr/bin/env python3
"""Smoke tests for SmartSales OS tools. Run: python3 -m unittest discover -s tests -v"""
import importlib.util
import json
import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent


def load(name, relpath):
    spec = importlib.util.spec_from_file_location(name, ROOT / relpath)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


agent_mod = load("smart_agent", "agent/smart_agent.py")
audit_mod = load("cost_audit", "tools/cost_audit.py")
leads_mod = load("score_leads", "leads/score_leads.py")


def restaurant():
    profile = json.loads((ROOT / "agent/presets/restaurant.json").read_text(encoding="utf-8"))
    return agent_mod.SmartAgent(profile)


class SmartAgentTests(unittest.TestCase):
    def test_service_price_is_exact_not_invented(self):
        a = restaurant()
        r = a.reply("بكم سعر الكباب العراقي؟")
        self.assertIn("12,000", r)
        self.assertEqual(a.lead["interest"], "الكباب العراقي")

    def test_generic_price_lists_services(self):
        r = restaurant().reply("شنو اسعاركم؟")
        self.assertIn("المندي", r)

    def test_hours_and_location_combined(self):
        r = restaurant().reply("متى تفتحون؟ و وين صايرين؟")
        self.assertIn("11 صباحاً", r)
        self.assertIn("الكورنيش", r)

    def test_booking_captures_lead(self):
        a = restaurant()
        r = a.reply("أريد أحجز، اسمي علي ورقمي 07701234567")
        self.assertEqual(a.lead["phone"], "07701234567")
        self.assertEqual(a.lead["name"], "علي")
        self.assertEqual(len(a.bookings), 1)
        self.assertIn("07701234567", r)

    def test_unknown_question_honest_handoff(self):
        r = restaurant().reply("عندكم توصيل لبغداد؟")
        # Honest fallback: must not claim a Baghdad delivery it cannot confirm,
        # and must offer the real human contact.
        self.assertIn("07701234567", r)
        self.assertNotIn("قاعة عوائل", r)  # unrelated FAQ must not leak in

    def test_clinic_preset(self):
        profile = json.loads((ROOT / "agent/presets/clinic.json").read_text(encoding="utf-8"))
        a = agent_mod.SmartAgent(profile)
        self.assertIn("30,000", a.reply("كم سعر فحص وتنظيف؟"))


class CostAuditTests(unittest.TestCase):
    def test_math(self):
        rows = [{
            "model": "m1", "requests": "1000", "input_tokens": "1000", "output_tokens": "500",
            "price_in_per_1m": "3", "price_out_per_1m": "15",
            "alt_model": "m2", "alt_price_in_per_1m": "0.3", "alt_price_out_per_1m": "1.2",
        }]
        lines, totals = audit_mod.analyse(rows)
        # now = 1*3? compute: in 1e6 tokens *$3=3.0 ; out 0.5e6*$15=7.5 -> 10.5
        self.assertAlmostEqual(lines[0]["now"], 10.5)
        self.assertAlmostEqual(lines[0]["alt"], 0.3 + 0.6)
        self.assertAlmostEqual(totals["saving"], 9.6)
        self.assertEqual(lines[0]["verdict"], "بدّل النموذج")


class ScoreLeadsTests(unittest.TestCase):
    def test_whatsapp_lead_ranks_higher(self):
        with_wa = {"has_whatsapp": "1", "rating": "4.5", "reviews": "100", "has_website": "0"}
        without = {"has_whatsapp": "0", "rating": "4.5", "reviews": "100", "has_website": "0"}
        self.assertGreater(leads_mod.score(with_wa), leads_mod.score(without))


class BundleFilesTests(unittest.TestCase):
    def test_all_presets_are_valid_json(self):
        for p in (ROOT / "agent").rglob("*.json"):
            json.loads(p.read_text(encoding="utf-8"))

    def test_all_workflows_are_valid_json_with_connections(self):
        for p in (ROOT / "workflows").glob("*.json"):
            d = json.loads(p.read_text(encoding="utf-8"))
            self.assertTrue(d["nodes"], p.name)
            self.assertTrue(d["connections"], p.name)


class WebhookExtractTests(unittest.TestCase):
    def test_generic_and_whatsapp_shapes(self):
        wh = load("webhook_demo", "agent/webhook_demo.py")
        self.assertEqual(wh.extract({"from": "0770", "message": "هلا"})[2], "هلا")
        wa = {"entry": [{"changes": [{"value": {"messages": [
            {"from": "9647700000000", "text": {"body": "بكم السعر؟"}}]}}]}]}
        sender, _name, text = wh.extract(wa)
        self.assertEqual(text, "بكم السعر؟")
        self.assertEqual(sender, "9647700000000")


class TelegramExtractTests(unittest.TestCase):
    def test_extracts_chat_and_text(self):
        tg = load("telegram_connector", "agent/telegram_connector.py")
        upd = {"update_id": 7, "message": {
            "from": {"first_name": "علي"}, "chat": {"id": 123}, "text": "بكم السعر؟"}}
        self.assertEqual(tg.extract_update(upd), ("123", "علي", "بكم السعر؟"))
        self.assertIsNone(tg.extract_update({"update_id": 8}))  # no message -> ignored


class SimplePriceTests(unittest.TestCase):
    def test_two_question_math(self):
        sp = load("simple_price", "tools/simple_price.py")
        r = sp.calculate(2000, "expensive")
        # expensive: 2000*(800/1e6*3 + 300/1e6*15) = 2000*(0.0024+0.0045) = 13.8
        self.assertAlmostEqual(r["now"], 13.8)
        # cheap: 2000*(800/1e6*0.3 + 300/1e6*1.2) = 2000*(0.00024+0.00036) = 1.2
        self.assertAlmostEqual(r["alt"], 1.2)
        self.assertAlmostEqual(r["saving_year"], (13.8 - 1.2) * 12)
        # already cheap -> no saving claimed
        self.assertEqual(sp.calculate(2000, "cheap")["saving_year"], 0.0)


class SiteStructureTests(unittest.TestCase):
    """Regression: calculator scripts must not be trapped inside the top
    HTML comment (they were inserted at the first '</body>' literal, which
    was inside that comment — so taps did nothing)."""

    @classmethod
    def setUpClass(cls):
        cls.html = (ROOT / "site" / "index.html").read_text(encoding="utf-8")

    def test_no_script_before_style_closes(self):
        self.assertGreater(self.html.index("<script>"), self.html.index("</style>"))

    def test_custom_number_input_exists(self):
        self.assertIn('id="convCustom"', self.html)

    def test_manual_pay_block_and_variable_exist(self):
        self.assertIn('id="manualPay"', self.html)
        self.assertIn("var PAYMENT_PHONE", self.html)
        self.assertIn('id="waOrderBtn"', self.html)

    def test_second_payment_number(self):
        self.assertIn("var PAYMENT_PHONE_2", self.html)
        self.assertIn('id="payNumber2"', self.html)
        self.assertIn('id="payNumber2Wrap"', self.html)

    def test_manual_pay_is_first(self):
        # Method 1 (local payment) must appear before the gateway box.
        self.assertLess(self.html.index('id="manualPay"'), self.html.index("جاهز تطلب؟"))
        self.assertIn("الطريقة الأولى", self.html)

    def test_preset_buttons_exist(self):
        self.assertIn('data-kind="conv"', self.html)
        self.assertIn('data-kind="tier"', self.html)


if __name__ == "__main__":
    unittest.main()
