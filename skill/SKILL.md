---
name: telegram-hook
description: >-
  Control the Telegram hook plugin for remote Cursor control via Telegram.
  Use when the user says telegram on, telegram off, enable telegram, disable
  telegram, telegram status, telegram hebrew, telegram english,
  /telegram_on, /telegram_off, /telegram_status, /telegram_lang_he,
  /telegram_lang_en, telegram on <bot-name>, or any variation of
  activating/deactivating the Telegram notification hook.
---

# Telegram Hook Control

Config: `cursor-telegram-hook/config.json` (relative to project root).

## Commands

**Enable** (`telegram on`, `/telegram_on`): run `python cursor-telegram-hook/setup.py on`. Confirm: "Telegram hook is ON."

**Enable with bot** (`telegram on <bot-name>`, `/telegram_on <bot-name>`): run `python cursor-telegram-hook/setup.py on <bot-name>`. This enables the hook AND assigns the named bot to the current project directory. Confirm: "Telegram hook is ON using bot <bot-name>."

**Disable** (`telegram off`, `/telegram_off`): run `python cursor-telegram-hook/setup.py off`. Confirm: "Telegram hook is OFF."

**Status** (`telegram status`, `/telegram_status`): read config, report enabled/language/wait_seconds/poll_interval/max_loops.

**Hebrew** (`telegram hebrew`, `/telegram_lang_he`): set `"language": "he"` in config. Confirm.

**English** (`telegram english`, `/telegram_lang_en`): set `"language": "en"` in config. Confirm.
