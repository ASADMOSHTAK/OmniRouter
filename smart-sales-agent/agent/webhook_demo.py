#!/usr/bin/env python3
"""
webhook_demo.py — A ready-to-point messaging endpoint for the SmartSales agent.

Accepts a simple JSON POST (or WhatsApp/Telegram-shaped payloads), runs the
offline SmartAgent from smart_agent.py against a business profile, and returns
the reply as JSON. This is the piece you point n8n / WhatsApp Cloud API /
Telegram webhook at once those accounts exist in your name.

Demo-grade security: no signature verification yet. In production put this
behind HTTPS and verify each provider's webhook signature (see DEPLOY.md).

Usage:
  python3 webhook_demo.py --business presets/restaurant.json --port 8010
  curl -s http://127.0.0.1:8010/health
  curl -s -X POST http://127.0.0.1:8010/webhook -H 'Content-Type: application/json' \
    -d '{"from":"07701234567","name":"علي","message":"بكم سعر الكباب؟"}'
"""
import argparse
import json
import pathlib
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from smart_agent import SmartAgent  # noqa: E402

AGENTS = {}  # sender id -> SmartAgent (keeps lead state per customer)


def extract(payload: dict):
    """Return (sender, name, text) from generic / WhatsApp / Telegram shapes."""
    # Generic shape used by our curl + simple integrations.
    if isinstance(payload.get("message"), str):
        return str(payload.get("from", "unknown")), payload.get("name"), payload["message"]
    # WhatsApp Cloud API shape.
    try:
        msg = payload["entry"][0]["changes"][0]["value"]["messages"][0]
        return str(msg.get("from", "whatsapp")), None, msg["text"]["body"]
    except Exception:
        pass
    # Telegram shape.
    try:
        m = payload["message"]
        return str(m.get("from", {}).get("id", "telegram")), m.get("from", {}).get("first_name"), m["text"]
    except Exception:
        pass
    return "unknown", None, ""


def make_handler(profile, business_name):
    class Handler(BaseHTTPRequestHandler):
        def _json(self, code, obj):
            body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            if self.path in ("/", "/health"):
                if self.path == "/":
                    html = (
                        "<!DOCTYPE html><html lang='ar' dir='rtl'><head><meta charset='utf-8'>"
                        f"<title>{business_name} — webhook</title></head><body style="
                        "'font-family:Tahoma;background:#0b1220;color:#eaf0fa;padding:40px'>"
                        f"<h1>{business_name} — نقطة ربط الرسائل</h1>"
                        "<p>الخادم يعمل. أرسل POST إلى <code>/webhook</code> بصيغة "
                        "<code>{&quot;from&quot;:&quot;0770…&quot;,&quot;message&quot;:&quot;…&quot;}</code></p>"
                        "</body></html>"
                    ).encode("utf-8")
                    self.send_response(200)
                    self.send_header("Content-Type", "text/html; charset=utf-8")
                    self.send_header("Content-Length", str(len(html)))
                    self.end_headers()
                    self.wfile.write(html)
                else:
                    self._json(200, {"ok": True, "business": business_name})
            else:
                self._json(404, {"ok": False, "error": "not found"})

        def do_POST(self):
            if self.path != "/webhook":
                self._json(404, {"ok": False, "error": "not found"})
                return
            try:
                length = int(self.headers.get("Content-Length") or 0)
                payload = json.loads(self.rfile.read(length).decode("utf-8") or "{}")
            except Exception as exc:
                self._json(400, {"ok": False, "error": f"bad json: {exc}"})
                return
            sender, name, text = extract(payload)
            agent = AGENTS.get(sender)
            if agent is None:
                agent = SmartAgent(profile)
                AGENTS[sender] = agent
            if name and not agent.lead.get("name"):
                agent.lead["name"] = name
            digits = "".join(c for c in sender if c.isdigit())
            if len(digits) >= 10 and not agent.lead.get("phone"):
                agent.lead["phone"] = digits
            if not text:
                self._json(400, {"ok": False, "error": "no message text found"})
                return
            reply = agent.reply(text)
            self._json(200, {"ok": True, "reply": reply, "lead": agent.lead,
                             "bookings": len(agent.bookings)})

        def log_message(self, fmt, *args):  # keep console quiet-ish
            sys.stderr.write("[webhook] %s\n" % (fmt % args))

    return Handler


def main(argv=None):
    ap = argparse.ArgumentParser(description="SmartSales messaging webhook (demo).")
    ap.add_argument("--business", default="presets/restaurant.json")
    ap.add_argument("--port", type=int, default=8010)
    ap.add_argument("--bind", default="0.0.0.0")
    args = ap.parse_args(argv)

    here = pathlib.Path(__file__).resolve().parent
    profile_path = pathlib.Path(args.business)
    if not profile_path.is_absolute():
        profile_path = here / args.business
    profile = json.loads(profile_path.read_text(encoding="utf-8"))
    business = profile.get("business_name", "business")

    server = ThreadingHTTPServer((args.bind, args.port), make_handler(profile, business))
    print(f"SmartSales webhook for '{business}' on http://{args.bind}:{args.port}/webhook", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        server.shutdown()
    return 0


if __name__ == "__main__":
    sys.exit(main())
