#!/usr/bin/env python3
"""
Install / uninstall the Telegram hook as a global Cursor rule.

Writes to Cursor's User-level "Rules for AI" (Settings → General → Rules for AI),
which applies across ALL projects — no per-project rule file needed.

Storage location:
  ~/Library/Application Support/Cursor/User/globalStorage/state.vscdb
  SQLite table: ItemTable, key: aicontext.personalContext

Usage:
  python install_cursor_global.py install
  python install_cursor_global.py uninstall
  python install_cursor_global.py status
"""

import json
import sqlite3
import sys
from pathlib import Path

PLUGIN_DIR = Path(__file__).parent
MARKER_START = "# ── telegram-hook-start ──"
MARKER_END = "# ── telegram-hook-end ──"

DB_PATH = (
    Path.home()
    / "Library"
    / "Application Support"
    / "Cursor"
    / "User"
    / "globalStorage"
    / "state.vscdb"
)
KEY = "aicontext.personalContext"


def _rule_block() -> str:
    script = PLUGIN_DIR / "send_and_wait.py"
    setup = PLUGIN_DIR / "setup.py"
    return (
        f"{MARKER_START}\n"
        f"Telegram hook: after every response, run:\n"
        f"  `uv run {script} --summary \"<2-sentence summary of what you just did, in the language set in config.json>\"`\n"
        f"(Exit 1 if disabled or no bot — done silently. Exit 0: reply in stdout — execute it and repeat, max 3 loops. Exit 2: done.)\n"
        f"Set block_until_ms=125000.\n"
        f"\n"
        f"Telegram control — when the user says any of these, run the command and confirm:\n"
        f'  "telegram on"       → `python {setup} on`\n'
        f'  "telegram on <bot>" → `python {setup} on <bot>`\n'
        f'  "telegram off"      → `python {setup} off`\n'
        f'  "telegram status"   → `python {setup} status`\n'
        f'  "telegram hebrew"   → `python {setup} lang he`\n'
        f'  "telegram english"  → `python {setup} lang en`\n'
        f"{MARKER_END}"
    )


def _read_db() -> str:
    if not DB_PATH.exists():
        return ""
    conn = sqlite3.connect(DB_PATH)
    try:
        row = conn.execute(
            "SELECT value FROM ItemTable WHERE key = ?", (KEY,)
        ).fetchone()
        return row[0] if row else ""
    finally:
        conn.close()


def _write_db(value: str) -> None:
    if not DB_PATH.exists():
        print(f"  ✗ Cursor database not found at {DB_PATH}")
        print("    Is Cursor installed?")
        sys.exit(1)
    conn = sqlite3.connect(DB_PATH)
    try:
        existing = conn.execute(
            "SELECT value FROM ItemTable WHERE key = ?", (KEY,)
        ).fetchone()
        if existing is None:
            conn.execute("INSERT INTO ItemTable (key, value) VALUES (?, ?)", (KEY, value))
        else:
            conn.execute("UPDATE ItemTable SET value = ? WHERE key = ?", (value, KEY))
        conn.commit()
    finally:
        conn.close()


def _strip_block(text: str) -> str:
    lines = text.splitlines()
    out, inside = [], False
    for line in lines:
        if line.strip() == MARKER_START:
            inside = True
            continue
        if line.strip() == MARKER_END:
            inside = False
            continue
        if not inside:
            out.append(line)
    result = "\n".join(out).strip()
    return result


def cmd_install() -> None:
    current = _read_db()
    if MARKER_START in current:
        cleaned = _strip_block(current)
    else:
        cleaned = current

    separator = "\n\n" if cleaned else ""
    new_value = cleaned + separator + _rule_block()
    _write_db(new_value)
    print(f"  ✓ Global Cursor rule installed")
    print(f"    Stored in: {DB_PATH}")
    print(f"    Key: {KEY}")
    print()
    print("  Restart Cursor for the rule to take effect.")
    print("  Then say 'telegram on' in any chat.")


def cmd_uninstall() -> None:
    current = _read_db()
    if MARKER_START not in current:
        print("  telegram-hook rule not found — nothing to remove.")
        return
    new_value = _strip_block(current)
    _write_db(new_value)
    print("  ✓ Global Cursor rule removed.")
    print("  Restart Cursor for the change to take effect.")


def cmd_status() -> None:
    current = _read_db()
    if not current:
        print("  Status: no global rules set")
    elif MARKER_START in current:
        print("  Status: telegram-hook rule is INSTALLED globally")
        print()
        # Show just the hook block
        inside = False
        for line in current.splitlines():
            if line.strip() == MARKER_START:
                inside = True
            if inside:
                print("  " + line)
            if line.strip() == MARKER_END:
                break
    else:
        print("  Status: telegram-hook rule is NOT installed (other rules exist)")
        print()
        print("  Current personalContext:")
        for line in current.splitlines()[:10]:
            print("  " + line)
        if len(current.splitlines()) > 10:
            print("  ...")


def main() -> None:
    cmd = sys.argv[1] if len(sys.argv) > 1 else "status"
    if cmd == "install":
        cmd_install()
    elif cmd == "uninstall":
        cmd_uninstall()
    elif cmd == "status":
        cmd_status()
    else:
        print(f"  Unknown command: {cmd}")
        print("  Usage: python install_cursor_global.py install|uninstall|status")
        sys.exit(1)


if __name__ == "__main__":
    main()
