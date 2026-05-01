import yfinance as yf
import pandas as pd
from datetime import datetime, timedelta


def fetch_stock_news(ticker, months=3):
    """
    Fetch recent news articles for a given stock ticker.

    Uses yfinance to retrieve news and filters results to the last `months` months.
    Each article includes the publication date, headline, publisher, and URL.

    Parameters:
        ticker (str): Stock ticker symbol (e.g. 'AAPL').
        months (int): How many months back to look. Default is 3.

    Returns:
        pd.DataFrame: Columns — date, title, publisher, url.
                      Sorted by date descending. Empty DataFrame if no news found.
    """
    stock = yf.Ticker(ticker)
    news = stock.news

    if not news:
        print(f"No news found for {ticker.upper()}.")
        return pd.DataFrame()

    cutoff = datetime.now() - timedelta(days=months * 30)

    articles = []
    for item in news:
        # yfinance >= 0.2.37 nests data under a 'content' key
        if 'content' in item:
            content = item['content']
            title = content.get('title', '')
            publisher = content.get('provider', {}).get('displayName', '')
            url = content.get('canonicalUrl', {}).get('url', content.get('url', ''))
            summary = content.get('summary', '')
            pub_date = content.get('pubDate', '')
            try:
                pub_time = datetime.fromisoformat(pub_date.replace('Z', '+00:00')).replace(tzinfo=None)
            except (ValueError, AttributeError):
                continue
        else:
            title = item.get('title', '')
            publisher = item.get('publisher', '')
            url = item.get('link', '')
            summary = item.get('summary', '')
            pub_time = datetime.fromtimestamp(item.get('providerPublishTime', 0))

        if pub_time >= cutoff:
            articles.append({
                'date': pub_time.strftime('%Y-%m-%d %H:%M'),
                'title': title,
                'publisher': publisher,
                'url': url,
                'summary': summary
            })

    df = pd.DataFrame(articles)
    if not df.empty:
        df = df.sort_values('date', ascending=False).reset_index(drop=True)
    return df


def print_news(df, ticker):
    """Print news articles to the console in a readable format."""
    if df.empty:
        print(f"No recent news found for {ticker.upper()}.")
        return

    print(f"\n{'='*60}")
    print(f"  Recent News for {ticker.upper()} (last 3 months)")
    print(f"{'='*60}")
    for _, row in df.iterrows():
        print(f"\n[{row['date']}]  {row['publisher']}")
        print(f"  {row['title']}")
        print(f"  {row['url']}")
    print(f"\n{'='*60}")
    print(f"  Total articles found: {len(df)}")
    print(f"{'='*60}\n")


if __name__ == "__main__":
    from main import ticker
    news_df = fetch_stock_news(ticker, months=3)
    print_news(news_df, ticker)
