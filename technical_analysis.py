import pandas as pd
import pandas_ta as ta


def calculate_macd(df):
    """
    Calculate MACD (Moving Average Convergence Divergence) for the given DataFrame.

    Uses standard parameters: fast EMA=12, slow EMA=26, signal EMA=9.
    Adds three columns to the DataFrame in-place:
      - MACD: the difference between the 12-period and 26-period EMA
      - MACD_Signal: 9-period EMA of the MACD line
      - MACD_Hist: histogram (MACD - Signal), shows momentum strength

    Parameters:
        df (pd.DataFrame): DataFrame with a 'Close' column.

    Returns:
        pd.DataFrame: The same DataFrame with MACD columns added.
    """
    macd = ta.macd(df['Close'])
    df['MACD'] = macd['MACD_12_26_9']
    df['MACD_Signal'] = macd['MACDs_12_26_9']
    df['MACD_Hist'] = macd['MACDh_12_26_9']
    return df

def identify_hammer(df):
    """
    Identify Hammer candlestick patterns in the given DataFrame.
    
    A Hammer pattern is characterized by:
    - A small real body at the upper end of the trading range.
    - A long lower shadow that is at least twice the length of the real body.
    - Little or no upper shadow.
    
    Parameters:
    df(pd.DataFrame): DataFrame containing 'Open', 'High', 'Low', and 'Close' columns.
    
    Returns:
    pd.Series: A boolean Series indicating where Hammer patterns are identified.
    """
    body_length = abs(df['Close'] - df['Open'])

    total_length = df['High'] - df['Low']
    lower_wick = df[['Open', 'Close']].min(axis=1) - df['Low']
    higher_wick = df['High'] - df['Open'].mask(df['Close'] > df['Open'], df['Close'])
    is_hammer = (body_length <= total_length * 0.3) & \
                (lower_wick >= body_length * 2) & \
                (higher_wick <= body_length * 0.1)
    return is_hammer

def identify_shooting_star(df):
    '''Identify Shooting Star candlestick patterns in the given DataFrame.'''

    body = abs(df['Close'] - df['Open'])
    total_range = df['High'] - df['Low']
    
    upper_body_edge = df[['Open', 'Close']].max(axis=1)
    upper_wick = df['High'] - upper_body_edge
    
    lower_body_edge = df[['Open', 'Close']].min(axis=1)
    lower_wick = lower_body_edge - df['Low']
    
    is_shooting_star = (upper_wick > (body * 1.5)) & \
                       (body < (total_range * 0.2)) & \
                       (lower_wick < (total_range * 0.1))
    
    return is_shooting_star

def get_smart_signals(df):
    # # תנאי בסיס: תמיד חייב להיות פטיש
    # is_hammer = df['is_hammer']
    
    # # אסטרטגיה א': פטיש בתיקון עמוק (RSI נמוך מאוד, לא משנה הממוצע)
    # oversold_hammer = is_hammer & (df['RSI'] < 45)
    
    # # אסטרטגיה ב': פטיש במגמת עלייה (מעל ממוצע 50, RSI סביר)
    # trend_hammer = is_hammer & (df['Close'] > df['SMA50']) & (df['RSI'] < 50)
    
    # # איחוד האיתותים
    # buy_signal = oversold_hammer | trend_hammer
    
    # # אותו דבר למכירה (הפוך)
    # sell_signal = (df['is_shooting_star'] & (df['RSI'] > 70)) | \
    #               (df['is_shooting_star'] & (df['Close'] < df['SMA50']) & (df['RSI'] > 55))
    
    # return buy_signal, sell_signal
    buy_signal = (df['is_hammer']) & (df['Close'] > df['SMA50'])
    return buy_signal, pd.Series(False, index=df.index)