"""
Simple Python Desktop Assistant (standard library only)

Features:
- Text-based command loop
- Supports: time, date, open (website), search (web), note (save/read), timer, calc (safe arithmetic), ip, joke, help, exit
- Optional text-to-speech using OS built-ins (PowerShell on Windows, `say` on macOS)
- No external Python packages required

Usage: python assistant.py
"""

import sys
import os
import platform
import subprocess
import webbrowser
import threading
import time
import datetime
import urllib.request
import urllib.parse
import shlex
import random
import ast

NOTES_FILE = "notes.txt"
JOKES = [
    "Why do programmers prefer dark mode? Because light attracts bugs!",
    "I told my computer I needed a break, and it said: 'No problem — I'll go to sleep.'",
    "Why do Java developers wear glasses? Because they don't C#!"
]


def speak(text: str) -> None:
    """Speak the given text using OS built-in tools (if available)."""
    text = str(text).replace('"', '')
    plat = platform.system().lower()
    if "windows" in plat:
        # Use PowerShell and SAPI.SpVoice (should be available on Windows)
        cmd = [
            "powershell",
            "-Command",
            f"(New-Object -ComObject SAPI.SpVoice).Speak('{text}')"
        ]
        try:
            subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except Exception:
            print("[speech] Unable to play audio on this system.")
    elif "darwin" in plat:
        try:
            subprocess.run(["say", text])
        except Exception:
            print("[speech] Unable to play audio on this system.")
    else:
        # On other systems, fallback to printing only
        print("[speech] (not supported on this OS)")


# Safe arithmetic evaluator using ast
ALLOWED_OPERATORS = {
    ast.Add: lambda a, b: a + b,
    ast.Sub: lambda a, b: a - b,
    ast.Mult: lambda a, b: a * b,
    ast.Div: lambda a, b: a / b,
    ast.Pow: lambda a, b: a ** b,
    ast.Mod: lambda a, b: a % b,
    ast.FloorDiv: lambda a, b: a // b,
}


def eval_expr(node):
    if isinstance(node, ast.Expression):
        return eval_expr(node.body)
    if isinstance(node, ast.Num):
        return node.n
    if isinstance(node, ast.BinOp):
        op_type = type(node.op)
        if op_type in ALLOWED_OPERATORS:
            return ALLOWED_OPERATORS[op_type](eval_expr(node.left), eval_expr(node.right))
        else:
            raise ValueError("Operator not allowed")
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
        val = eval_expr(node.operand)
        return +val if isinstance(node.op, ast.UAdd) else -val
    raise ValueError("Invalid expression")


def safe_eval(expr: str):
    try:
        node = ast.parse(expr, mode="eval")
        return eval_expr(node)
    except Exception as e:
        raise ValueError("Could not evaluate expression: " + str(e))


def get_time():
    return datetime.datetime.now().strftime("%H:%M:%S")


def get_date():
    return datetime.datetime.now().strftime("%Y-%m-%d")


def open_website(target: str):
    if not (target.startswith("http://") or target.startswith("https://")):
        if "." not in target:
            # treat as search term
            return webbrowser.open(f"https://www.google.com/search?q={urllib.parse.quote(target)}")
        target = "https://" + target
    return webbrowser.open(target)


def search_web(query: str):
    url = f"https://www.google.com/search?q={urllib.parse.quote(query)}"
    return webbrowser.open(url)


def open_email(recipient: str = None, subject: str = None, body: str = None, use_gmail: bool = False):
    """Open default mail client using mailto: or Gmail compose in browser."""
    recipient = recipient or ''
    subject = subject or ''
    body = body or ''
    if use_gmail:
        # Gmail compose URL
        url = f"https://mail.google.com/mail/?view=cm&fs=1&to={urllib.parse.quote(recipient)}&su={urllib.parse.quote(subject)}&body={urllib.parse.quote(body)}"
    else:
        url = f"mailto:{recipient}?subject={urllib.parse.quote(subject)}&body={urllib.parse.quote(body)}"
    return webbrowser.open(url)


def open_whatsapp(phone: str, message: str = None):
    """Open WhatsApp Web or wa.me link with prefilled message."""
    msg = urllib.parse.quote(message or '')
    # Prefer wa.me short link which works for mobile and desktop
    url = f"https://wa.me/{phone}?text={msg}"
    return webbrowser.open(url)


def append_note(text: str):
    with open(NOTES_FILE, "a", encoding="utf-8") as f:
        f.write(f"{datetime.datetime.now().isoformat()} - {text}\n")


def read_notes():
    if not os.path.exists(NOTES_FILE):
        return "No notes yet."
    with open(NOTES_FILE, "r", encoding="utf-8") as f:
        return f.read().strip()


def set_timer(seconds: int, message: str = "Timer finished!"):
    def _alarm():
        time.sleep(seconds)
        print(f"\n[TIMER] {message}")
        speak(message)
    t = threading.Thread(target=_alarm, daemon=True)
    t.start()
    return t


def get_ip():
    try:
        with urllib.request.urlopen("https://api.ipify.org") as r:
            return r.read().decode('utf-8')
    except Exception as e:
        return f"Unable to fetch IP: {e}"


def print_help():
    help_text = """
Available commands:
- help                          : Show this help
- time                          : Show current time
- date                          : Show today's date
- open <site|url>               : Open a website (e.g., open youtube.com)
- search <query>                : Search web using default browser
- email [recipient] [-s "subject"] [-b "body"] [-g] : Open mail composer (use -g for Gmail)
- email compose                 : Interactively compose an email
- whatsapp <phone> [message]    : Open WhatsApp chat (wa.me) with optional message
- whatsapp compose              : Interactively compose WhatsApp message
- note <text>                   : Save a note
- read notes                    : Display all saved notes
- timer <seconds> [message]     : Start a non-blocking timer
- calc <expression>             : Calculate a math expression (e.g., calc 2+2*3)
- ip                            : Show external IP address
- joke                          : Tell a joke
- speak <text>                  : Speak the given text (if supported)
- exit / quit                   : Exit assistant
"""
    print(help_text)


def main():
    print("Simple Python Assistant (standard library only)")
    print("Type 'help' to see available commands.\n")
    speak("Hello, I am ready.")

    while True:
        try:
            cmd = input("Jarvis> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break

        if not cmd:
            continue

        parts = shlex.split(cmd)
        key = parts[0].lower()
        args = parts[1:]

        try:
            if key in ("exit", "quit"):
                print("Goodbye!")
                break
            elif key == "help":
                print_help()
            elif key == "time":
                out = get_time()
                print(out)
                speak(out)
            elif key == "date":
                out = get_date()
                print(out)
                speak(out)
            elif key == "open" and args:
                target = " ".join(args)
                print(f"Opening {target}...")
                open_website(target)
            elif key == "search" and args:
                q = " ".join(args)
                print(f"Searching for: {q}")
                search_web(q)
            elif key == "email":
                # email [recipient] [-s "subject"] [-b "body"] [-g]  or email compose
                if not args or args[0].lower() in ("compose", "c"):
                    recipient = input("To: ").strip()
                    subject = input("Subject: ").strip()
                    body = input("Body: ").strip()
                    open_email(recipient, subject, body)
                    print("Email composer opened.")
                else:
                    recipient = None
                    subject = ''
                    body = ''
                    use_gmail = False
                    i = 0
                    while i < len(args):
                        a = args[i]
                        if a in ("-s", "--subject") and i + 1 < len(args):
                            subject = args[i+1]; i += 2
                        elif a in ("-b", "--body") and i + 1 < len(args):
                            body = args[i+1]; i += 2
                        elif a in ("-g", "--gmail"):
                            use_gmail = True; i += 1
                        else:
                            if recipient is None:
                                recipient = a
                            else:
                                body = ' '.join([body, a]).strip()
                            i += 1
                    if recipient:
                        open_email(recipient, subject, body, use_gmail)
                        print("Email composer opened.")
                    else:
                        print("Usage: email [recipient] [-s \"subject\"] [-b \"body\"] [-g]  or email compose")
            elif key in ("whatsapp", "wa"):
                if not args or args[0].lower() in ("compose", "c"):
                    phone = input("Phone (countrycode+number, no +): ").strip()
                    msg = input("Message: ").strip()
                    open_whatsapp(phone, msg)
                    print("WhatsApp link opened.")
                else:
                    phone = args[0]
                    msg = " ".join(args[1:]) if len(args) > 1 else ""
                    open_whatsapp(phone, msg)
                    print("WhatsApp link opened.")
            elif key == "note" and args:
                text = " ".join(args)
                append_note(text)
                print("Note saved.")
            elif cmd.lower() == "read notes":
                print(read_notes())
            elif key == "timer" and args:
                try:
                    secs = int(args[0])
                    msg = " ".join(args[1:]) if len(args) > 1 else "Timer finished!"
                    set_timer(secs, msg)
                    print(f"Timer set for {secs} seconds.")
                except ValueError:
                    print("Please provide the number of seconds, e.g., 'timer 10 Take a break')")
            elif key == "calc" and args:
                expr = " ".join(args)
                try:
                    res = safe_eval(expr)
                    print(res)
                    speak(res)
                except Exception as e:
                    print(f"Calc error: {e}")
            elif key == "ip":
                ip = get_ip()
                print(f"External IP: {ip}")
            elif key == "joke":
                joke = random.choice(JOKES)
                print(joke)
                speak(joke)
            elif key == "speak" and args:
                text = " ".join(args)
                print(f"Speaking: {text}")
                speak(text)
            else:
                print("Unrecognized command. Type 'help' to see available commands.")
        except Exception as e:
            print(f"Error: {e}")


if __name__ == "__main__":
    main()
