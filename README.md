# ai-expense-bot

A simple Telegram bot I built to track my spending without opening a spreadsheet every time. You just send it a message like "spent 40 on dinner" and it uses GPT to parse the amount and category, then saves it to a local SQLite database.

## What it does

- Parses natural language expense messages via gpt-4o-mini
- Saves everything to SQLite locally (no cloud database needed)
- `/stats` shows a breakdown by category for the current month
- `/history` shows the last 10 entries with delete buttons
- Optional allowlist so only you can use it if you deploy it somewhere

## Setup

```bash
git clone <this repo>
cd ai-expense-bot

pip install -r requirements.txt

cp .env.example .env
# edit .env with your tokens
```

You need a Telegram bot token (from [@BotFather](https://t.me/botfather)) and an OpenAI API key.

Then just run it:

```bash
python bot.py
```

The SQLite file gets created automatically on first run.

## Usage

Just send the bot any message describing an expense:

- "spent 12.50 on coffee"
- "groceries 85"
- "uber 22 to the airport"
- "paid rent 1200"

It'll confirm what it parsed and give you a delete button in case it got something wrong.

## Deploying

I run this on a cheap VPS with a simple systemd service. No Docker needed since it's just Python + a SQLite file. If you want to be fancy you could run it on Railway or Fly.io but honestly for a personal bot it's overkill.

## Notes

- Uses `gpt-4o-mini` which is cheap - parsing a typical expense costs a fraction of a cent
- The categories are hardcoded in `gpt.py`, edit them to fit how you actually spend money
- No currency conversion (yet) - just use whatever currency you think in
- The bot has no memory between sessions other than the SQLite file, so back that up if you care about the data
