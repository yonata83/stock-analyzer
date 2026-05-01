import yfinance as yf
import pandas as pd
import pandas_ta as ta

from visualizer import plot_stock_data
from technical_analysis import identify_hammer, identify_shooting_star, get_smart_signals, calculate_macd
from backtest import run_backtest_pro
from stock_news import fetch_stock_news


ticker = 'msft'
df = yf.download(ticker, period='5y', interval='1d', auto_adjust=True)

if isinstance(df.columns, pd.MultiIndex):
    df.columns = df.columns.get_level_values(0)

df['RSI'] = ta.rsi(df['Close'], length=14)
df['SMA200'] = df['Close'].rolling(window=200).mean()
df['SMA50'] = df['Close'].rolling(window=50).mean()
df = calculate_macd(df)


##Find Hammer patterns
df['is_hammer'] = identify_hammer(df)
hammers_found = df[df['is_hammer'] == True]
##Find Shooting Star patterns
df['is_shooting_star'] = identify_shooting_star(df)
shooting_stars_found = df[df['is_shooting_star'] == True]
##Generate smart signals
df['buy_signal'], df['sell_signal'] = get_smart_signals(df)
# Backtest the buy signals
report = run_backtest_pro(df)

if isinstance(report, dict):
    print("\n" + "="*30)
    print(f" STRATEGY RESULTS for {ticker}")
    print(f" Total Trades: {report['trades']}")        # שונה מ-'total_trades' ל-'trades'
    print(f" Win Rate: {report['win_rate']:.2f}%")
    print(f" Avg. Profit: {report['avg_profit']:.2f}%") # שונה מ-'avg_return' ל-'avg_profit'
    print("="*30)
else:
    print("\nNo 'Smart Buy' signals were found for a backtest.")

print(f"--- Analysis for {ticker} ---")
print(df.tail())

if __name__ == "__main__":
    print("Generating chart...")
    news_df = fetch_stock_news(ticker, months=3)
    plot_stock_data(df, ticker, news_df)