import plotly.graph_objects as go
from plotly.subplots import make_subplots

# Function to plot stock data with candlestick
def plot_stock_data(df, ticker, news_df=None):
    has_news = news_df is not None and not news_df.empty
    rows = 4 if has_news else 3
    specs = [[{"type": "xy"}], [{"type": "xy"}], [{"type": "xy"}]]
    row_heights = [1.5, 0.5, 0.5]
    titles = ('', 'RSI', 'MACD')
    if has_news:
        specs.append([{"type": "table"}])
        row_heights.append(0.8)
        titles = ('', 'RSI', 'MACD', 'Recent News (3 months)')

    fig = make_subplots(rows=rows,
                        cols=1,
                        shared_xaxes=True,
                        vertical_spacing=0.06,
                        row_heights=row_heights,
                        specs=specs,
                        subplot_titles=titles)
    
    fig.add_trace(go.Candlestick(x=df.index,
                                 open=df['Open'],
                                 high=df['High'],
                                 low=df['Low'],
                                 close=df['Close'],
                                 name='Price', 
                                 line=dict(width=1), 
                                 whiskerwidth=0.5),
                                 row=1, col=1)
    
# Add RSI line plot
    fig.add_trace(go.Scatter(x=df.index, y=df['RSI'], mode='lines', name='RSI',line=dict(color='purple')), row=2, col=1)

    fig.add_hline(y=70, line_dash="dash", line_color="red", row=2, col=1)
    fig.add_hline(y=30, line_dash="dash", line_color="green", row=2, col=1)
# Add SMA lines
    # 50-day SMA (in orange)
    fig.add_trace(go.Scatter(
        x=df.index, 
        y=df['SMA50'],
        line=dict(color='orange', width=1.5),
        name='SMA 50'
    ), row=1, col=1)

    # 200-day SMA (in royal blue, dashed)
    fig.add_trace(go.Scatter(
        x=df.index, 
        y=df['SMA200'],
        line=dict(color='royalblue', width=2, dash='dash'), # קו מקווקו לממוצע הארוך
        name='SMA 200'
    ), row=1, col=1)

#Add markers for Hammer patterns
    hammers = df[df['is_hammer'] == True]

    if not hammers.empty:
        fig.add_trace(go.Scatter(
            x=hammers.index,
            y=hammers['Low'] * 0.99, # נשים את הסימן מעט מתחת למחיר הנמוך
            mode='markers',
            marker=dict(
                symbol='triangle-up',
                size=12,
                color='lime',
                line=dict(width=1, color='black')
            ),
            name='Hammer Signal'
        ), row=1, col=1)

    #Add markers for Shooting Star patterns
    # הוספת סימנים עבור כוכב נופל (Shooting Stars)
    stars = df[df['is_shooting_star'] == True]

    if not stars.empty:
        fig.add_trace(go.Scatter(
            x=stars.index,
            y=stars['High'] * 1.01, # נשים את הסימן 1% מעל השיא
            mode='markers',
            marker=dict(
                symbol='triangle-down',
                size=12,
                color='red',
                line=dict(width=1, color='black')
            ),
            name='Shooting Star Signal'
        ), row=1, col=1)
    
    smart_buys = df[df['buy_signal'] == True]
    if not smart_buys.empty:
        fig.add_trace(go.Scatter(
            x=smart_buys.index,
            y=smart_buys['Low'] * 0.97, # נמוך יותר מהחץ הרגיל
            mode='markers+text',
            marker=dict(symbol='star', size=15, color='gold'),
            text="STRONG BUY",
            textposition="bottom center",
            name='Smart Buy'
        ), row=1, col=1)

    hist_colors = ['green' if v >= 0 else 'red' for v in df['MACD_Hist'].fillna(0)]
    fig.add_trace(go.Bar(x=df.index, y=df['MACD_Hist'], name='MACD Hist', marker_color=hist_colors, opacity=0.5), row=3, col=1)
    fig.add_trace(go.Scatter(x=df.index, y=df['MACD'], mode='lines', name='MACD', line=dict(color='blue', width=1.2)), row=3, col=1)
    fig.add_trace(go.Scatter(x=df.index, y=df['MACD_Signal'], mode='lines', name='Signal', line=dict(color='orange', width=1.2)), row=3, col=1)
    fig.add_hline(y=0, line_dash="dash", line_color="gray", line_width=1, row=3, col=1)

    if has_news:
        fig.add_trace(go.Table(
            header=dict(
                values=['<b>Date</b>', '<b>Title</b>', '<b>Publisher</b>'],
                fill_color='#2a2a2a',
                font=dict(color='white', size=12),
                align='left',
                height=28
            ),
            cells=dict(
                values=[news_df['date'], news_df['title'], news_df['publisher']],
                fill_color='#1a1a1a',
                font=dict(color='#dddddd', size=11),
                align='left',
                height=24
            )
        ), row=4, col=1)

    fig.update_layout(title=f'Analysis for {ticker}', xaxis_rangeslider_visible=False, bargap=0.8)
    fig.show()