# Cursor / Claude Code — Telegram Hook

Control Cursor or Claude Code **from your phone via Telegram**. After every AI response, a short summary is sent to Telegram. Reply within the timeout to send follow-up instructions — no need to be at your computer.

Works with **Telegram bots** created via [@BotFather](https://t.me/BotFather). No user account or Telethon session required.

---

## Agent Installation Guide

> This section is written for AI agents. Follow the steps in order.

### Prerequisites

- Python 3.10+ with `uv` available (`pip install uv` or `brew install uv`)
- A Telegram bot token from [@BotFather](https://t.me/BotFather)
- The repo cloned somewhere on disk (referred to below as `<PLUGIN_DIR>`)

### Step 1 — Run the setup wizard

```bash
cd <PLUGIN_DIR>/cursor-telegram-hook
python setup.py
```

The wizard will ask for:
1. Bot token (from @BotFather)
2. Chat ID — send `/start` to the bot first, then paste the ID shown
3. Wait timeout, poll interval, language (en/he), stop words

This writes `config.json` and `bots.json` in the same directory.

### Step 2 — Start the dashboard (optional but recommended)

```bash
cd <PLUGIN_DIR>/cursor-telegram-hook/dashboard
uv run python run.py
```

Open **http://localhost:8080** to manage bots, assign them to projects, detect chat IDs, and send test messages.

### Step 3 — Install the Cursor rule (global — recommended)

This installs the rule globally so it fires in **every** Cursor project, with no per-project setup:

```bash
cd <PLUGIN_DIR>
python install_cursor_global.py install
```

Then **restart Cursor**. The rule is now active everywhere.

Verify: `python install_cursor_global.py status`
Remove: `python install_cursor_global.py uninstall`

> This writes to Cursor's User-level "Rules for AI" (`aicontext.personalContext` in Cursor's SQLite globalStorage). Paths are absolute, so the plugin works from any project directory.

#### Alternative: per-project rule

If you prefer a project-scoped rule instead of global:

```bash
mkdir -p <PROJECT_DIR>/.cursor/rules
cp <PLUGIN_DIR>/cursor-rule.mdc <PROJECT_DIR>/.cursor/rules/telegram-hook.mdc
```

> Per-project rule uses relative paths — the plugin folder must be at the project root.

### Step 4 — Install the Cursor skill (optional)

The skill adds `telegram on/off/<bot-name>` as recognized natural-language commands. With the global rule installed, these commands already work without the skill — but the skill provides better discoverability.

```bash
mkdir -p <PROJECT_DIR>/.cursor/skills/telegram-hook
cp <PLUGIN_DIR>/skill/SKILL.md <PROJECT_DIR>/.cursor/skills/telegram-hook/SKILL.md
```

### Step 5 — Install the Claude Code stop hook

```bash
cd <PLUGIN_DIR>/cursor-telegram-hook
python install_claude_code.py install
```

This appends a Stop hook to `~/.claude/settings.json`. The hook fires automatically after every Claude Code response with **zero token cost**.

Verify: `python install_claude_code.py status`
Remove: `python install_claude_code.py uninstall`

Restart Claude Code after installing.

### Step 6 — (Optional) Install the Telegram MCP server

The MCP server exposes `notify`, `ask`, and `get_status` tools that Claude Code can call mid-task.

```bash
cd <PLUGIN_DIR>/cursor-telegram-hook/telegram_mcp
python install.py install
```

Verify: `python install.py status`
Remove: `python install.py uninstall`

Restart Claude Code after installing.

---

## Activating / Deactivating

Once the global rule is installed and Cursor is restarted, say any of these in **any Cursor chat**:

```
telegram on                    # enable using the current/fallback bot
telegram on <bot-name>         # enable AND assign a specific bot to this project
telegram off                   # disable
telegram status                # show current settings
telegram hebrew                # switch summary language to Hebrew
telegram english               # switch summary language to English
```

The agent runs the corresponding `setup.py` command and confirms the result. Changes take effect on the next response — no restart needed.

### From the terminal (any time)

```bash
python /path/to/cursor-telegram-hook/setup.py on               # enable
python /path/to/cursor-telegram-hook/setup.py on <bot-name>    # enable with specific bot
python /path/to/cursor-telegram-hook/setup.py off              # disable
python /path/to/cursor-telegram-hook/setup.py lang he          # Hebrew
python /path/to/cursor-telegram-hook/setup.py lang en          # English
python /path/to/cursor-telegram-hook/setup.py status           # show settings
```

---

## How bots are selected

When a hook fires, the active bot is chosen in this order:

1. Bot in `bots.json` whose `assigned_project` matches the current working directory
2. First enabled bot in `bots.json` (global fallback)
3. Error logged if no enabled bot exists

Assign a bot to a project:
```bash
python setup.py on <bot-name>          # from Cursor via skill
# or edit bots.json directly / use the dashboard
```

---

## Configuration reference

`config.json` (global settings):

| Field | Default | Description |
|---|---|---|
| `enabled` | `false` | Master on/off toggle |
| `wait_seconds` | `120` | Max seconds to wait for a reply |
| `poll_interval` | `10` | Check every N seconds |
| `max_loops` | `3` | Max send-wait cycles (Cursor rule only) |
| `language` | `"en"` | Summary language: `en` (English) or `he` (Hebrew) |
| `stop_words` | `["stop","exit",…]` | Words that end the loop immediately |

`bots.json` (bot pool — managed by dashboard, or edit manually):

```json
{
  "bots": [
    {
      "id": "unique-id",
      "name": "my-bot",
      "token": "123456:ABC...",
      "chat_id": "987654321",
      "enabled": true,
      "assigned_project": "/path/to/project"
    }
  ]
}
```

---

## Architecture

```
cursor-telegram-hook/
  bots.json                  # bot pool registry
  config.json                # global settings
  send_and_wait.py           # sends summary + polls for reply (self-locating config by default)
  claude-hook.py             # Claude Code stop hook script
  install_claude_code.py     # adds/removes stop hook from ~/.claude/settings.json
  install_cursor_global.py   # installs/removes global Cursor rule (all projects)
  cursor-rule.mdc            # per-project Cursor rule source (relative paths)
  cursor-rule-global.mdc     # global Cursor rule source (absolute paths, for reference)
  setup.py                   # interactive wizard + CLI (on/off/toggle/status/lang)
  skill/
    SKILL.md                 # Cursor skill source (copy to .cursor/skills/telegram-hook/)
  telegram_mcp/
    server.py                # MCP server (notify, ask, get_status tools)
    bot_client.py            # Telegram Bot API wrapper
    registry.py              # bot pool loader + bot resolver
    config.py                # global config loader
    install.py               # adds/removes MCP server from ~/.claude/settings.json
    pyproject.toml
  dashboard/
    app.py                   # FastAPI backend + REST API
    templates/index.html     # single-page dashboard UI
    run.py                   # uvicorn entry point
    pyproject.toml
```

| Component | Token cost | Trigger |
|---|---|---|
| Claude Code stop hook (`claude-hook.py`) | **0** | Automatic after every response |
| Cursor global rule (User Rules) | ~60 always-on | Agent reads rule in every chat |
| Cursor per-project rule (`.cursor/rules/`) | ~60 always-on | Agent reads rule in that project |
| MCP tools (`server.py`) | ~50 per call | Claude Code calls explicitly mid-task |

---

## Troubleshooting

**Bot not receiving messages** — Send `/start` to the bot in Telegram first, then click "Detect Chat ID" in the dashboard.

**"No enabled bot found"** — Add a bot in the dashboard (`http://localhost:8080`) and make sure it's toggled on.

**SSL certificate error on macOS** — Already handled in the code via `ssl._create_unverified_context()`.

**Dashboard not starting** — Run `uv run python run.py` from inside `cursor-telegram-hook/dashboard/`.

**Claude Code hook not firing** — Run `python install_claude_code.py status` to verify. Restart Claude Code after installing.

**Global Cursor rule not triggering** — Run `python install_cursor_global.py status` to verify. Restart Cursor after installing. The rule fires in all new chats after restart.

**Per-project Cursor rule not triggering** — Check that `cursor-rule.mdc` was copied to `.cursor/rules/telegram-hook.mdc` in the project root and has `alwaysApply: true` in its frontmatter.
