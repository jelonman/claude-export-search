# claude-export-search

**Search your Claude (Claude.ai) history from the command line.** Claude has no real search over
your past conversations — but you can export them all (**Settings → Privacy → Export data**), which
emails a ZIP with `conversations.json`. This script searches every message in it and shows ranked
matches with context.

```bash
python3 claude_export_search.py conversations.json "token bucket"
# or point it at the downloaded zip:
python3 claude_export_search.py claude-export.zip "token bucket"
```

- ✅ Accepts the raw export **.zip** or the extracted `conversations.json`
- ✅ Regex queries, case-insensitive, ranked by match count, highlighted snippets
- ✅ `--role human` / `--role assistant` to search only your side or Claude's
- ✅ No dependencies — Python 3 standard library only; runs entirely locally

## Want more than keyword search?

For **semantic** search (by meaning), asking questions answered from your own history with citations,
and your **Claude + ChatGPT + Gemini** archives searchable together in one place, that's exactly what
**[Backscroll](https://backscroll.xyz)** does — upload the same export and go. To grab one Claude chat
in a click instead of the full export, there's **[AI Chat Exporter](https://petescribe5.gumroad.com/l/tbnxg)**.

## AI chat export toolkit
- [claude-export-to-markdown](https://github.com/jelonman/claude-export-to-markdown) — Claude export → Markdown
- [chatgpt-export-to-markdown](https://github.com/jelonman/chatgpt-export-to-markdown) — ChatGPT export → Markdown
- [chatgpt-export-stats](https://github.com/jelonman/chatgpt-export-stats) — wrapped-style ChatGPT stats
- [chatgpt-export-search](https://github.com/jelonman/chatgpt-export-search) — search your ChatGPT export

## License

MIT — do whatever you like.
