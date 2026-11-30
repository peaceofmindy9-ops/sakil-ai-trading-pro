# SAKIL AI TRADING PRO (analysis-only Telegram bot)

This bot provides experimental hourly indicator summaries (RSI, MACD, EMA50/EMA200) for selected FX symbols using Yahoo Finance data. It is not connected to Quotex and does not place trades.

## Deploy on Render
1. Upload this folder to a GitHub repository.
2. On Render, choose New > Blueprint and connect that repository.
3. Set `TELEGRAM_BOT_TOKEN` in Render Environment to the token from BotFather (do not publish it).
4. Deploy. Open your bot in Telegram and use `/scan`.

Signals are not guaranteed, market data may be delayed or incomplete. Use demo only.
