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

Plugin: `/Users/michaelto/projects/cursor-telegram-hook/`
Config: `config.json` in that directory (managed by `setup.py`).

## Commands

**Enable** (`telegram on`, `/telegram_on`):
Run `python /Users/michaelto/projects/cursor-telegram-hook/setup.py on`
Confirm: "Telegram hook is ON."

**Enable with bot** (`telegram on <bot-name>`, `/telegram_on <bot-name>`):
Run `python /Users/michaelto/projects/cursor-telegram-hook/setup.py on <bot-name>`
This enables the hook AND assigns the named bot to the current project directory.
Confirm: "Telegram hook is ON using bot <bot-name>."

**Disable** (`telegram off`, `/telegram_off`):
Run `python /Users/michaelto/projects/cursor-telegram-hook/setup.py off`
Confirm: "Telegram hook is OFF."

**Status** (`telegram status`, `/telegram_status`):
Run `python /Users/michaelto/projects/cursor-telegram-hook/setup.py status`
Report the enabled/language/wait_seconds/poll_interval/max_loops values.

**Hebrew** (`telegram hebrew`, `/telegram_lang_he`):
Run `python /Users/michaelto/projects/cursor-telegram-hook/setup.py lang he`
Confirm: "Telegram summaries will be sent in Hebrew."

**English** (`telegram english`, `/telegram_lang_en`):
Run `python /Users/michaelto/projects/cursor-telegram-hook/setup.py lang en`
Confirm: "Telegram summaries will be sent in English."
