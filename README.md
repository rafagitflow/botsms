# Telegram SMS Reseller Bot

Minimal scaffold for a Telegram bot that lists SMS-Activate services and uses Asaas for payments.

Setup

1. Create a Python virtualenv and install dependencies:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

2. Set environment variables in your shell or a `.env` file:

```
TELEGRAM_BOT_TOKEN=your_bot_token
SMS_ACTIVATE_API_KEY=your_sms_activate_key
ASAAS_API_KEY=your_asaas_key
```

3. Run the bot:

```bash
python bot.py
```

Notes

- This is a starting point: adapt endpoints and parsing to the exact SMS-Activate and Asaas API responses. The scaffold includes `sms_activate.py`, `asaas.py`, and `storage.py`.
- For production, secure the API keys and use a database instead of the JSON file.
