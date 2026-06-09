#!/usr/bin/env python3
"""
claude_export_search.py — search your Claude (Claude.ai) history from the command line.

Anthropic lets you export your full Claude history (Settings -> Privacy -> Export data),
which emails a ZIP with `conversations.json`. Claude.ai has no real search over your old
chats — this searches every message in the export and shows ranked matches with context.

Usage:
    python3 claude_export_search.py conversations.json "regex query"
    python3 claude_export_search.py claude-export.zip "vector index" -n 5

No dependencies — Python 3 standard library only. Everything runs locally.
"""
import argparse
import json
import re
import zipfile
from datetime import datetime, timezone


def _load_export(path):
    if path.lower().endswith(".zip"):
        with zipfile.ZipFile(path) as z:
            name = next((n for n in z.namelist() if n.endswith("conversations.json")), None)
            if not name:
                raise SystemExit("No conversations.json found inside the zip.")
            with z.open(name) as f:
                return json.loads(f.read().decode("utf-8"))
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def _msg_text(m):
    if m.get("text"):
        return m["text"].strip()
    blocks = m.get("content")
    if isinstance(blocks, list):
        return "\n".join((b.get("text") or "") if isinstance(b, dict) else (b if isinstance(b, str) else "") for b in blocks).strip()
    if isinstance(blocks, str):
        return blocks.strip()
    return ""


def _messages(convo):
    rows = []
    for m in (convo.get("chat_messages") or convo.get("messages") or []):
        sender = (m.get("sender") or m.get("role") or ((m.get("author") or {}).get("role")) or "human").lower()
        text = _msg_text(m)
        if text:
            rows.append((sender, text, m.get("created_at") or m.get("create_time")))
    return rows


def _snippet(text, pat, width=160):
    m = pat.search(text)
    if not m:
        return text[:width].replace("\n", " ")
    start = max(0, m.start() - width // 2)
    end = min(len(text), m.end() + width // 2)
    s = ("…" if start else "") + text[start:end].replace("\n", " ") + ("…" if end < len(text) else "")
    return pat.sub(lambda mm: f"\033[1m{mm.group(0)}\033[0m", s, count=3)


def _ts(t):
    if isinstance(t, (int, float)):
        try:
            return datetime.fromtimestamp(t, tz=timezone.utc).strftime("%Y-%m-%d")
        except (ValueError, OSError, OverflowError):
            return "?"
    try:
        return datetime.fromisoformat(str(t).replace("Z", "+00:00")).strftime("%Y-%m-%d")
    except (ValueError, TypeError):
        return "?"


def main():
    ap = argparse.ArgumentParser(description="Search your Claude conversations.json export.")
    ap.add_argument("input", help="Path to conversations.json OR the Claude export .zip")
    ap.add_argument("query", help="Search query (regex, case-insensitive)")
    ap.add_argument("-n", "--num", type=int, default=10, help="Max results (default 10)")
    ap.add_argument("--role", choices=["human", "assistant"], help="Only your messages or Claude's")
    args = ap.parse_args()

    try:
        pat = re.compile(args.query, re.IGNORECASE)
    except re.error:
        pat = re.compile(re.escape(args.query), re.IGNORECASE)

    data = _load_export(args.input)
    convos = [c for c in (data if isinstance(data, list) else data.get("conversations", [data])) if isinstance(c, dict)]

    hits = []
    for c in convos:
        title = c.get("name") or c.get("title") or "Untitled"
        for sender, text, t in _messages(c):
            if args.role and sender != args.role:
                continue
            matches = pat.findall(text)
            if matches:
                hits.append((len(matches), title, sender, text, t))

    hits.sort(key=lambda h: h[0], reverse=True)
    if not hits:
        print(f'No matches for "{args.query}".')
        return
    print(f'\n{len(hits)} message(s) match "{args.query}" — top {min(args.num, len(hits))}:\n')
    for score, title, sender, text, t in hits[: args.num]:
        who = "You" if sender in ("human", "user") else "Claude"
        print(f"  \033[36m{title}\033[0m  ({_ts(t)}, {who}, {score}×)")
        print(f"    {_snippet(text, pat)}\n")


if __name__ == "__main__":
    main()
