# Simple Python Desktop Assistant 🐍🤖

This is a minimal desktop assistant written using only Python's standard library (no external packages).

## Features ✅
- Text-based command loop in the terminal
- Commands: `time`, `date`, `open`, `search`, `note`, `read notes`, `timer`, `calc`, `ip`, `joke`, `speak`, `help`, `exit`
- Optional TTS using built-in OS tools (PowerShell on Windows, `say` on macOS)
- Notes saved to `notes.txt`

## How to run 🔧
1. Open a terminal in this project folder.
2. Run: `python assistant.py`

## Examples
- `time` — show current time
- `open youtube.com` — open a website
- `search python tutorial` — open web search
- `email recipient@example.com -s "Hello" -b "How are you?"` — open mail composer
- `email compose` — interactive compose
- `whatsapp 1234567890 "Hello!"` — open WhatsApp chat in browser
- `whatsapp compose` — interactive compose
- `note remember to buy milk` — append a timestamped note
- `read notes` — display saved notes
- `timer 10 Take a break` — set a 10-second timer
- `calc 2 + 3 * 4` — evaluate arithmetic (safe)
- `ip` — show external IP address
- `joke` — get a random joke
- `speak Hello world` — speak text (if supported)

## Notes
- Uses only Python standard library modules.
- TTS relies on OS built-in commands, so behavior may vary across platforms.

---

Enjoy! ✨
