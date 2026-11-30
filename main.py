import os, asyncio, yfinance as yf, pandas as pd, ta
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes

TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🔥 SAKIL AI TRADING PRO V2 🔥\n\n"
        "Command:\n"
        "/signal BTC\n"
        "/signal GOLD\n"
        "/signal EURUSD"
    )

def get_signal(symbol_map, symbol):
    ticker = symbol_map.get(symbol.upper(), symbol.upper())
    df = yf.download(ticker, period="1d", interval="15m", progress=False)
    if df.empty:
        return "Data pawa jay nai."
    df.columns = [c[0] if isinstance(c, tuple) else c for c in df.columns]
    close = df['Close']
    rsi = ta.momentum.RSIIndicator(close, window=14).rsi().iloc[-1]
    macd = ta.trend.MACD(close).macd().iloc[-1]
    sig = ta.trend.MACD(close).macd_signal().iloc[-1]
    price = close.iloc[-1]
    ema = ta.trend.EMAIndicator(close, window=50).ema_indicator().iloc[-1]
    if rsi < 30 and macd > sig:
        s = "🟢 STRONG BUY"
    elif rsi > 70 and macd < sig:
        s = "🔴 STRONG SELL"
    elif macd > sig and price > ema:
        s = "🟢 BUY"
    elif macd < sig and price < ema:
        s = "🔴 SELL"
    else:
        s = "🟡 WAIT"
    return f"📊 {symbol.upper()} | Price: {price:.2f}\nRSI: {rsi:.1f}\nSignal: {s}\n\n⚠️ Eta sudhu analysis."

async def signal(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("Likho: /signal BTC")
        return
    symbol = context.args[0]
    m = {"BTC":"BTC-USD","GOLD":"GC=F","EURUSD":"EURUSD=X","GBPUSD":"GBPUSD=X","XAUUSD":"GC=F"}
    await update.message.reply_text("AI analysis kortesi...")
    await update.message.reply_text(get_signal(m, symbol))

async def main():
    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("signal", signal))
    await app.run_polling()

if __name__ == "__main__":
    asyncio.run(main())
