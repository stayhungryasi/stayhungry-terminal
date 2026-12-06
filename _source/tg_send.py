"""Send a report to the StayhungryASI.HUB Telegram channel (bot: HUB_shafer_bot).

Reusable by any workflow: give it a file (or --text) in Telegram HTML; a line with only '@@@' splits cards.
Allowed tags: <b> <i> <u> <s> <code> <pre> <tg-spoiler> <blockquote> <blockquote expandable> <a href="https://...">.
Escape other < > & as &lt; &gt; &amp;. <blockquote expandable> shows 3 lines and folds the rest (tap to open).
Link buttons: a line made only of [[label|https://...]] items becomes one row of buttons under that card.

Env:
  TELEGRAM_BOT_TOKEN  required, never printed
  TELEGRAM_CHAT_ID    optional; if empty the known HUB channel candidates are probed with getChat
  DRY_RUN=1           only check formatting, send nothing

  python3 _source/tg_send.py report.md
  python3 _source/tg_send.py --text "<b>hello</b>"
  python3 _source/tg_send.py --whoami        # show which chat the bot resolves to, send nothing
"""
import argparse
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request

LIMIT = 3900
# Telegram Web showed #-4341599170: Bot API id is -100<id> for a channel/supergroup, -<id> for a basic group.
CANDIDATES = ["-1004341599170", "-4341599170"]
TAGS = "b|i|u|s|code|pre|tg-spoiler|blockquote"
ALLOWED = re.compile(rf"</?({TAGS})>|<blockquote expandable>|<a href=\"https?://[^\"<>]+\">|</a>")
BUTTON = re.compile(r"\[\[([^\[\]|]+)\|(https?://[^\s\]]+)\]\]")
BUTTON_LINE = re.compile(r"^\s*(\[\[[^\[\]|]+\|https?://[^\s\]]+\]\]\s*)+$")
TOKEN_RE = re.compile(r"bot[0-9]+:[A-Za-z0-9_-]+")


def api(token, method, data):
    req = urllib.request.Request(f"https://api.telegram.org/bot{token}/{method}",
                                 data=urllib.parse.urlencode(data).encode())
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        try:
            return json.load(e)
        except Exception:
            return {"ok": False, "description": f"HTTP {e.code}"}
    except Exception as e:
        return {"ok": False, "description": TOKEN_RE.sub("bot***", str(e))}


def cards(text):
    out = []
    for part in re.split(r"^\s*@@@\s*$", text, flags=re.M):
        part = part.strip()
        while len(part) > LIMIT:
            cut = part.rfind("\n", 0, LIMIT)
            cut = cut if cut > 500 else LIMIT
            out.append(part[:cut].strip())
            part = part[cut:].strip()
        if part:
            out.append(part)
    return out


def check(card):
    rest = ALLOWED.sub("", card)
    if "<" in rest or ">" in rest:
        return "tag not allowed, or unescaped < >"
    stack = []
    for m in re.finditer(rf"<(/?)({TAGS}|a)(?=[\s>])[^>]*>", card):
        if not m.group(1):
            stack.append(m.group(2))
        elif not stack or stack.pop() != m.group(2):
            return "tags do not pair up"
    return "tag left open" if stack else None


def split_buttons(card):
    """Pull [[label|url]] lines out of a card -> (text, inline_keyboard rows)."""
    rows, keep = [], []
    for line in card.splitlines():
        if BUTTON_LINE.match(line):
            rows.append([{"text": t.strip(), "url": u} for t, u in BUTTON.findall(line)])
        else:
            keep.append(line)
    return "\n".join(keep).strip(), rows


def plain(card):
    return re.sub(r"<[^>]+>", "", card).replace("&lt;", "<").replace("&gt;", ">").replace("&amp;", "&")


def resolve_chat(token):
    given = os.getenv("TELEGRAM_CHAT_ID", "").strip()
    for cid in ([given] if given else CANDIDATES):
        r = api(token, "getChat", {"chat_id": cid})
        if r.get("ok"):
            c = r["result"]
            print(f"chat: {c.get('title') or c.get('username')} · type {c.get('type')} · id {c['id']}")
            return str(c["id"])
        print(f"chat {cid}: {r.get('description')}")
    sys.exit("No reachable chat. Is HUB_shafer_bot an admin of the channel? Set TELEGRAM_CHAT_ID if the id differs.")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("file", nargs="?")
    ap.add_argument("--text")
    ap.add_argument("--whoami", action="store_true")
    a = ap.parse_args()
    dry = os.getenv("DRY_RUN", "") == "1"
    token = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()

    if a.whoami:
        if not token:
            sys.exit("TELEGRAM_BOT_TOKEN is not set")
        me = api(token, "getMe", {})
        print(f"bot: @{me.get('result', {}).get('username')}" if me.get("ok") else f"getMe: {me.get('description')}")
        resolve_chat(token)
        return

    text = a.text if a.text is not None else open(a.file or "report.md", encoding="utf-8").read()
    split = [split_buttons(c) for c in cards(text)]
    cs, kbs = [c for c, _ in split], [k for _, k in split]
    if not cs:
        sys.exit("report is empty")
    bad = [(i + 1, e) for i, c in enumerate(cs) if (e := check(c))]
    print(f"cards {len(cs)} · chars {[len(c) for c in cs]} · buttons {[sum(map(len, k)) for k in kbs]} · format errors {bad or 'none'}")
    if dry:
        sys.exit(1 if bad else 0)
    if not token:
        sys.exit("TELEGRAM_BOT_TOKEN is not set")
    chat = resolve_chat(token)
    fails = 0
    for i, (c, kb) in enumerate(zip(cs, kbs), 1):
        data = dict(chat_id=chat, text=c, link_preview_options=json.dumps({"is_disabled": True}))
        if kb:
            data["reply_markup"] = json.dumps({"inline_keyboard": kb})
        if not check(c):
            data["parse_mode"] = "HTML"
        else:
            data["text"] = plain(c)
        r = api(token, "sendMessage", data)
        how = "" if "parse_mode" in data else " (plain text: format errors)"
        if not r.get("ok") and "parse_mode" in data:   # rejected markup: send plain text once
            how = f" (plain text: Telegram rejected the markup: {r.get('description')})"
            data.pop("parse_mode")
            data["text"] = plain(c)
            r = api(token, "sendMessage", data)
        ok = r.get("ok")
        print(f"card {i}: {'sent, message_id ' + str(r['result']['message_id']) + how if ok else 'FAILED ' + TOKEN_RE.sub('bot***', str(r.get('description')))}")
        fails += 0 if ok else 1
        time.sleep(1.2)
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
