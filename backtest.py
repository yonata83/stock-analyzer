import pandas as pd


"""
מבצע בדיקה רטרואקטיבית על איתותי הקנייה.
נכנסים לעסקה בנר שאחרי האיתות, ויוצאים אחרי X ימים.
"""
def run_backtest_pro(df, stop_loss_pct=5.0, take_profit_pct=10.0, max_days=10):
    signals = df[df['buy_signal'] == True].copy()
    if signals.empty: return "No signals"

    results = []
    for index, row in signals.iterrows():
        current_pos = df.index.get_loc(index)
        entry_price = df.iloc[current_pos + 1]['Open']
        
        # נבדוק מה קורה בימים הבאים
        found_exit = False
        for d in range(1, max_days + 1):
            if current_pos + d >= len(df): break
            
            day_high = df.iloc[current_pos + d]['High']
            day_low = df.iloc[current_pos + d]['Low']
            day_close = df.iloc[current_pos + d]['Close']

            # בדיקת Take Profit
            if day_high >= entry_price * (1 + take_profit_pct/100):
                results.append(take_profit_pct)
                found_exit = True
                break
            
            # בדיקת Stop Loss
            if day_low <= entry_price * (1 - stop_loss_pct/100):
                results.append(-stop_loss_pct)
                found_exit = True
                break
        
        # אם לא הגענו ל-SL או TP תוך 10 ימים, יוצאים במחיר הסגירה האחרון
        if not found_exit and current_pos + max_days < len(df):
            exit_price = df.iloc[current_pos + max_days]['Close']
            results.append(((exit_price - entry_price) / entry_price) * 100)

    return {
        "trades": len(results),
        "win_rate": len([r for r in results if r > 0]) / len(results) * 100,
        "avg_profit": sum(results) / len(results)
    }