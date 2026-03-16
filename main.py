import os
import sys
from dotenv import load_dotenv
from pathlib import Path

load_dotenv()

from news_fetcher import fetch_construction_safety_news
from newsletter import render_newsletter
from email_sender import send_newsletter


def run(preview_only: bool = False) -> None:
    """
    뉴스 수집 → HTML 생성 → 이메일 발송.
    preview_only=True 이면 이메일 발송 없이 preview.html만 저장.
    """
    keyword = os.getenv("NEWS_KEYWORD", "건설안전")
    count = int(os.getenv("NEWS_COUNT", "20"))

    print(f"[1/3] 뉴스 수집 중... (키워드: {keyword}, 최대 {count}건)")
    articles = fetch_construction_safety_news(keyword, count)

    if not articles:
        print("수집된 뉴스가 없습니다. 종료합니다.")
        return

    print(f"      수집 완료: {len(articles)}건")

    print("[2/3] 뉴스레터 HTML 생성 중...")
    html = render_newsletter(articles)

    # 미리보기 파일 저장
    preview_path = Path(__file__).parent / "preview.html"
    preview_path.write_text(html, encoding="utf-8")
    print(f"      미리보기 파일 저장: {preview_path}")

    if preview_only:
        print("      (preview_only 모드 — 이메일 발송 건너뜀)")
        return

    print("[3/3] 이메일 발송 중...")
    send_newsletter(html)
    print("완료.")


if __name__ == "__main__":
    # python main.py --preview  →  이메일 발송 없이 preview.html만 생성
    preview = "--preview" in sys.argv
    run(preview_only=preview)
