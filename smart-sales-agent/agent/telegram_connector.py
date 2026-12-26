#!/usr/bin/env python3
"""
telegram_connector.py — Connect the SmartSales agent to YOUR phone via Telegram.

This is the fastest way to get the agent answering on your own phone:
1. On your phone open Telegram and message @BotFather -> /newbot
   (choose a name + a username ending in "bot"). It gives you a token.
2. Run this script on a computer that stays on, with the token in an
   environment variable (never commit it, never share it):
       # Linux/macOS
       TELEGRAM_BOT_TOKEN=xxxx python3 agent/telegram_connector.py
       # Windows PowerShell
       $env:TELEGRAM_BOT_TOKEN="xxxx"; python3 agent\telegram_connector.py
3. Open your bot in Telegram on your phone and send /start — the agent replies.

How it works: long-polling getUpdates (no public server / HTTPS needed),
one SmartAgent session per chat, replies re-use the exact same brain as the
website demo and the webhook. Standard library only.

Safety: the token is a password for your bot. Keep it secret; if it leaks,
revoke it in BotFather with /revoke and generate a new one.
"""
import argparse
import json
import os
import pathlib
import sys
import urllib.request
import urllib.error

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from smart_agent import SmartAgent  # noqa: E402

API = "https://api.telegram.org/bot{token}/{method}"
START_TEXT = (
    "هلا! أنا مندوبكم الذكي على تيليجرام.\n"
    "أگدر أجاوب على الأسعار والخدمات، أوقات الدوام، العنوان، وأجهّز الحجز.\n"
    "جرّبوا تسألوني: «بكم الخدمة؟» أو «أريد أحجز»."
)


def extract_update(update):
    """(chat_id, first_name, text) from a Telegram update, or None."""
    msg = update.get("message") or {}
    chat = (msg.get("chat") or {})
    text = msg.get("text") or ""
    if not chat.get("id") or not text:
        return None
    return str(chat["id"]), (msg.get("from") or {}).get("first_name"), text


class TelegramBot:
    def __init__(self, token, profile):
        self.token = token
        self.profile = profile
        self.agents = {}

    def call(self, method, payload=None, timeout=40):
        url = API.format(token=self.token, method=method)
        data = None
        if payload is not None:
            data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(url, data=data,
                                     headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))

    def reply_for(self, chat_id, name, text):
        agent = self.agents.get(chat_id)
        if agent is None:
            agent = SmartAgent(self.profile)
            self.agents[chat_id] = agent
        if name and not agent.lead.get("name"):
            agent.lead["name"] = name
        if text.strip().startswith("/start"):
            return START_TEXT
        return agent.reply(text)

    def poll_once(self, offset):
        """One long-poll round. Returns (new_offset, replies_sent)."""
        res = self.call("getUpdates", {"offset": offset, "timeout": 30}, timeout=45)
        sent = 0
        for upd in res.get("result", []):
            offset = upd.get("update_id", offset) + 1
            parsed = extract_update(upd)
            if not parsed:
                continue
            chat_id, name, text = parsed
            self.call("sendMessage", {"chat_id": chat_id,
                                      "text": self.reply_for(chat_id, name, text)})
            sent += 1
        return offset, sent

    def serve_forever(self):
        offset = 0
        print("SmartSales Telegram connector running. Message your bot on your phone.")
        print("Stop with Ctrl+C.")
        while True:
            try:
                offset, _sent = self.poll_once(offset)
            except urllib.error.HTTPError as exc:
                if exc.code in (401, 404):
                    print("خطأ: التوكن مو صحيح أو البوت محذوف/ملغي. "
                          "انسخ التوكن من جديد من رسالة BotFather وتأكد ما بيه مسافة زايدة.")
                    return
                print(f"network hiccup (HTTP {exc.code}); retrying in 3s...", flush=True)
                import time
                time.sleep(3)
            except urllib.error.URLError as exc:
                print(f"network hiccup ({exc.reason}); retrying in 3s...", flush=True)
                import time
                time.sleep(3)


def main(argv=None):
    ap = argparse.ArgumentParser(description="SmartSales agent on your Telegram (long polling).")
    ap.add_argument("--business", default="presets/restaurant.json")
    ap.add_argument("--token", default=os.environ.get("TELEGRAM_BOT_TOKEN", ""),
                    help="bot token (prefer the TELEGRAM_BOT_TOKEN env var)")
    ap.add_argument("--once", action="store_true",
                    help="poll a single round (with a 0s timeout) then exit — connectivity check")
    args = ap.parse_args(argv)

    if not args.token:
        ap.error("no token: set TELEGRAM_BOT_TOKEN or pass --token (get one from @BotFather)")

    here = pathlib.Path(__file__).resolve().parent
    profile_path = pathlib.Path(args.business)
    if not profile_path.is_absolute():
        profile_path = here / args.business
    profile = json.loads(profile_path.read_text(encoding="utf-8"))

    bot = TelegramBot(args.token, profile)
    if args.once:
        try:
            res = bot.call("getUpdates", {"offset": 0, "timeout": 0}, timeout=15)
        except urllib.error.HTTPError as exc:
            if exc.code in (401, 404):
                print("التوكن مو صحيح أو البوت ملغي. انسخ التوكن من جديد من BotFather.")
            else:
                print(f"خطأ من تيليجرام: HTTP {exc.code}")
            return 2
        except urllib.error.URLError as exc:
            print(f"ما وصل لتيليجرام (الإنترنت؟): {exc.reason}")
            return 2
        print("تمام ✓ التوكن صحيح وتيليجرام يوصل. شغّل الوصلة بدون --once وخليها مفتوحة، وبعدين دز /start لبوتك.")
        return 0
    try:
        bot.serve_forever()
    except KeyboardInterrupt:
        print("\nstopped.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
