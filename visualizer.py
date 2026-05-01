import webbrowser
import tempfile
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from technical_analysis import find_support_resistance


def _build_news_accordion(news_df, ticker):
    items = []
    for i, row in news_df.iterrows():
        summary = row.get('summary', '') or ''
        summary_block = f'<p class="summary">{summary}</p>' if summary else ''
        url = row.get('url', '')
        read_more = (f'<a href="{url}" target="_blank" class="read-more">Read full article →</a>'
                     if url else '')
        items.append(f"""
        <div class="accordion-item">
            <h2 class="accordion-header">
                <button class="accordion-button collapsed" type="button"
                        data-bs-toggle="collapse" data-bs-target="#news{i}">
                    <span class="news-date">{row['date']}</span>
                    <span class="news-title ms-3">{row['title']}</span>
                </button>
            </h2>
            <div id="news{i}" class="accordion-collapse collapse">
                <div class="accordion-body">
                    <p class="publisher">📰 {row['publisher']}</p>
                    {summary_block}
                    {read_more}
                </div>
            </div>
        </div>""")

    return f"""
    <div class="container-fluid px-4 mt-4 mb-5">
        <h5 class="mb-3">📰 Recent News — {ticker.upper()} ({len(news_df)} articles)</h5>
        <div class="accordion accordion-flush" id="newsAccordion">
            {''.join(items)}
        </div>
    </div>"""


def plot_stock_data(df, ticker, news_df=None):
    has_news = news_df is not None and not news_df.empty

    fig = make_subplots(rows=3,
                        cols=1,
                        shared_xaxes=True,
                        vertical_spacing=0.08,
                        row_heights=[1.5, 0.5, 0.5],
                        subplot_titles=('', 'RSI', 'MACD'))

    fig.add_trace(go.Candlestick(x=df.index,
                                 open=df['Open'],
                                 high=df['High'],
                                 low=df['Low'],
                                 close=df['Close'],
                                 name='Price',
                                 line=dict(width=1),
                                 whiskerwidth=0.5),
                                 row=1, col=1)

    fig.add_trace(go.Scatter(x=df.index, y=df['RSI'], mode='lines', name='RSI',
                             line=dict(color='purple')), row=2, col=1)
    fig.add_hline(y=70, line_dash="dash", line_color="red", row=2, col=1)
    fig.add_hline(y=30, line_dash="dash", line_color="green", row=2, col=1)

    fig.add_trace(go.Scatter(x=df.index, y=df['SMA50'],
                             line=dict(color='orange', width=1.5),
                             name='SMA 50'), row=1, col=1)

    fig.add_trace(go.Scatter(x=df.index, y=df['SMA200'],
                             line=dict(color='royalblue', width=2, dash='dash'),
                             name='SMA 200'), row=1, col=1)

    hammers = df[df['is_hammer'] == True]
    if not hammers.empty:
        fig.add_trace(go.Scatter(
            x=hammers.index,
            y=hammers['Low'] * 0.99,
            mode='markers',
            marker=dict(symbol='triangle-up', size=12, color='lime',
                        line=dict(width=1, color='black')),
            name='Hammer Signal'
        ), row=1, col=1)

    stars = df[df['is_shooting_star'] == True]
    if not stars.empty:
        fig.add_trace(go.Scatter(
            x=stars.index,
            y=stars['High'] * 1.01,
            mode='markers',
            marker=dict(symbol='triangle-down', size=12, color='red',
                        line=dict(width=1, color='black')),
            name='Shooting Star Signal'
        ), row=1, col=1)

    smart_buys = df[df['buy_signal'] == True]
    if not smart_buys.empty:
        fig.add_trace(go.Scatter(
            x=smart_buys.index,
            y=smart_buys['Low'] * 0.97,
            mode='markers+text',
            marker=dict(symbol='star', size=15, color='gold'),
            text="STRONG BUY",
            textposition="bottom center",
            name='Smart Buy'
        ), row=1, col=1)

    support_levels, resistance_levels = find_support_resistance(df)
    for level in support_levels:
        fig.add_hline(y=level, line_dash="dot", line_color="lime", line_width=1.2,
                      annotation_text=f"S {level:.2f}", annotation_position="left",
                      annotation_font=dict(color="lime", size=10), row=1, col=1)
    for level in resistance_levels:
        fig.add_hline(y=level, line_dash="dot", line_color="tomato", line_width=1.2,
                      annotation_text=f"R {level:.2f}", annotation_position="left",
                      annotation_font=dict(color="tomato", size=10), row=1, col=1)

    hist_colors = ['green' if v >= 0 else 'red' for v in df['MACD_Hist'].fillna(0)]
    fig.add_trace(go.Bar(x=df.index, y=df['MACD_Hist'], name='MACD Hist',
                         marker_color=hist_colors, opacity=0.5, width=86400000 * 0.7), row=3, col=1)
    fig.add_trace(go.Scatter(x=df.index, y=df['MACD'], mode='lines', name='MACD',
                             line=dict(color='blue', width=1.2)), row=3, col=1)
    fig.add_trace(go.Scatter(x=df.index, y=df['MACD_Signal'], mode='lines', name='Signal',
                             line=dict(color='orange', width=1.2)), row=3, col=1)
    fig.add_hline(y=0, line_dash="dash", line_color="gray", line_width=1, row=3, col=1)

    fig.update_layout(title=f'Analysis for {ticker}',
                      xaxis_rangeslider_visible=False,
                      bargap=0.8)

    if not has_news:
        fig.show()
        return

    chart_html = fig.to_html(include_plotlyjs='cdn', full_html=False)
    accordion_html = _build_news_accordion(news_df, ticker)

    full_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>{ticker.upper()} — Stock Analysis</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
    <style>
        body {{ background-color: #111; color: #eee; font-family: sans-serif; }}
        .accordion-item {{ background-color: #1e1e1e; border-color: #333; }}
        .accordion-button {{ background-color: #1e1e1e; color: #eee; font-size: 0.9em; }}
        .accordion-button:not(.collapsed) {{ background-color: #2a2a2a; color: #fff; box-shadow: none; }}
        .accordion-button:focus {{ box-shadow: none; }}
        .accordion-button::after {{ filter: invert(1); }}
        .accordion-body {{ background-color: #161616; color: #ccc; }}
        .news-date {{ color: #888; font-size: 0.8em; white-space: nowrap; flex-shrink: 0; }}
        .news-title {{ font-size: 0.92em; }}
        .publisher {{ color: #aaa; font-size: 0.82em; margin-bottom: 8px; }}
        .summary {{ font-size: 0.88em; color: #bbb; margin-bottom: 10px; }}
        .read-more {{ color: #4a9eff; text-decoration: none; font-size: 0.88em; }}
        .read-more:hover {{ text-decoration: underline; }}
        h5 {{ color: #ddd; }}
    </style>
</head>
<body>
    {chart_html}
    {accordion_html}
    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js"></script>
</body>
</html>"""

    tmp = tempfile.NamedTemporaryFile(delete=False, suffix='.html', mode='w', encoding='utf-8')
    tmp.write(full_html)
    tmp.close()
    webbrowser.open(f'file://{tmp.name}')
