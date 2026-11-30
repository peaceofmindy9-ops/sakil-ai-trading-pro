import os
import logging
import asyncio
from datetime import datetime, timezone
import yfinance as yf
import pandas as pd
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

logging.basicConfig(level=logging.INFO)
TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
PAIRS = {
    'EURUSD': 'EURUSD=X', 'GBPUSD': 'GBPUSD=X', 'USDJPY': 'USDJPY=X',
    'AUDUSD': 'AUDUSD=X', 'USDCAD': 'USDCAD=X', 'USDCHF': 'USDCHF=X',
}

def analyze(symbol):
    data = yf.download(symbol, period='60d', interval='1h', auto_adjust=False, progress=False)
    if data is None or data.empty or len(data) < 220:
        return None
    if isinstance(data.columns, pd.MultiIndex):
        data.columns = data.columns.get_level_values(0)
    close = data['Close'].dropna()
    ema50 = close.ewm(span=50, adjust=False).mean()
    ema200 = close.ewm(span=200, adjust=False).mean()
    delta = close.diff()
    gain = delta.clip(lower=0).ewm(alpha=1/14, adjust=False).mean()
    loss = (-delta.clip(upper=0)).ewm(alpha=1/14, adjust=False).mean()
    rs = gain / loss.replace(0, pd.NA)
    rsi = 100 - (100 / (1 + rs))
    macd_line = close.ewm(span=12, adjust=False).mean() - close.ewm(span=26, adjust=False).mean()
    signal_line = macd_line.ewm(span=9, adjust=False).mean()
    last = float(close.iloc[-1]); r = float(rsi.iloc[-1]); m = float(macd_line.iloc[-1]); s = float(signal_line.iloc[-1]); e50 = float(ema50.iloc[-1]); e200 = float(ema200.iloc[-1])
    bullish = last > e50 > e200 and m > s and 50 < r < 70
    bearish = last < e50 < e200 and m < s and 30 < r < 50
    label = 'UP setup' if bullish else ('DOWN setup' if bearish else 'NO TRADE')
    reason = f'Price {last:.5g} | RSI {r:.1f} | EMA50 {e50:.5g} | EMA200 {e200:.5g} | MACD {m:.5g} / signal {s:.5g}'
    return label, reason

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text('SAKIL AI TRADING PRO (analysis-only)\nCommands:\n/scan - scan pairs\n/pairs - pair list\n\nSignals are experimental and not financial advice. No guaranteed win rate.')

async def pairs_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text('Pairs: ' + ', '.join(PAIRS.keys()))

async def scan(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text('Scanning hourly data; this may take a minute...')
    out = []
    for name, ticker in PAIRS.items():
        try:
            result = await asyncio.to_thread(analyze, ticker)
            if result:
                label, reason = result
                out.append(f'{name}: {label}\n{reason}')
            else:
                out.append(f'{name}: data unavailable')
        except Exception as e:
            logging.exception('Analysis failed for %s', name)
            out.append(f'{name}: data unavailable')
    stamp = datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')
    await update.message.reply_text('H1 scan | ' + stamp + '\n\n' + '\n\n'.join(out) + '\n\nEducational signals only. Validate on demo; data may be delayed or incomplete.')

async def main():
    if not TOKEN:
        raise RuntimeError('TELEGRAM_BOT_TOKEN environment variable is missing')
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler('start', start))
    app.add_handler(CommandHandler('pairs', pairs_cmd))
    app.add_handler(CommandHandler('scan', scan))
    await app.run_polling()

if __name__ == '__main__':
    import nest_asyncio
    nest_asyncio.apply()
    asyncio.run(main())
