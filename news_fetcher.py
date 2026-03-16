import feedparser
import requests
from datetime import datetime, timedelta, timezone
from urllib.parse import quote
import os


def fetch_construction_safety_news(keyword: str = "건설안전", count: int = 20) -> list[dict]:
    """
    구글 뉴스 RSS에서 건설안전 관련 최근 3개월 뉴스를 최신순으로 반환.
    """
    encoded_keyword = quote(keyword)
    rss_url = (
        f"https://news.google.com/rss/search"
        f"?q={encoded_keyword}&hl=ko&gl=KR&ceid=KR:ko"
    )

    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/120.0.0.0 Safari/537.36"
        )
    }

    response = requests.get(rss_url, headers=headers, timeout=15)
    response.raise_for_status()

    feed = feedparser.parse(response.content)

    three_months_ago = datetime.now(timezone.utc) - timedelta(days=90)

    articles = []
    for entry in feed.entries:
        published_tuple = entry.get("published_parsed")
        if not published_tuple:
            continue

        published_dt = datetime(*published_tuple[:6], tzinfo=timezone.utc)

        if published_dt < three_months_ago:
            continue

        source = ""
        if hasattr(entry, "source") and hasattr(entry.source, "title"):
            source = entry.source.title
        elif entry.get("tags"):
            source = entry.tags[0].get("term", "")

        summary = entry.get("summary", "")
        # 구글 뉴스 RSS summary에 포함된 HTML 태그 제거
        import re
        summary = re.sub(r"<[^>]+>", "", summary).strip()

        articles.append({
            "title": entry.get("title", "").strip(),
            "link": entry.get("link", ""),
            "source": source,
            "published": published_dt,
            "published_str": published_dt.strftime("%Y-%m-%d"),
            "summary": summary,
        })

    # 최신순 정렬
    articles.sort(key=lambda x: x["published"], reverse=True)

    return articles[:count]


if __name__ == "__main__":
    keyword = os.getenv("NEWS_KEYWORD", "건설안전")
    articles = fetch_construction_safety_news(keyword)
    print(f"수집된 기사 수: {len(articles)}")
    for i, a in enumerate(articles[:5], 1):
        print(f"\n[{i}] {a['published_str']} | {a['source']}")
        print(f"    {a['title']}")
        print(f"    {a['link']}")
