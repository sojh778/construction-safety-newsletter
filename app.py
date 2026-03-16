"""
건설안전 뉴스레터 웹 UI
실행: python app.py
접속: http://localhost:5000
"""
import os
import json
import threading
from datetime import datetime
from pathlib import Path

from flask import Flask, render_template, request, jsonify, send_file
from dotenv import load_dotenv, set_key

load_dotenv()

app = Flask(__name__, template_folder="templates")

# 실행 로그 (메모리 내 보관, 최대 50건)
_logs: list[dict] = []
_log_lock = threading.Lock()


def add_log(level: str, message: str):
    entry = {
        "time": datetime.now().strftime("%H:%M:%S"),
        "level": level,
        "message": message,
    }
    with _log_lock:
        _logs.insert(0, entry)
        if len(_logs) > 50:
            _logs.pop()


# ─── 페이지 ──────────────────────────────────────────────────

@app.route("/")
def index():
    settings = _load_settings()
    preview_exists = (Path(__file__).parent / "preview.html").exists()
    return render_template("ui.html", settings=settings, preview_exists=preview_exists)


@app.route("/preview-file")
def preview_file():
    path = Path(__file__).parent / "preview.html"
    if not path.exists():
        return "미리보기 파일이 없습니다. 먼저 [뉴스 미리보기]를 실행하세요.", 404
    return send_file(path)


# ─── API ─────────────────────────────────────────────────────

@app.route("/api/preview", methods=["POST"])
def api_preview():
    """뉴스 수집 + HTML 생성 (이메일 발송 없음)"""
    def _run():
        try:
            add_log("info", "뉴스 수집 시작...")
            from news_fetcher import fetch_construction_safety_news
            from newsletter import render_newsletter

            keyword = os.getenv("NEWS_KEYWORD", "건설안전")
            count = int(os.getenv("NEWS_COUNT", "20"))
            articles = fetch_construction_safety_news(keyword, count)

            add_log("info", f"뉴스 수집 완료: {len(articles)}건")

            if not articles:
                add_log("warn", "수집된 뉴스가 없습니다.")
                return

            html = render_newsletter(articles)
            preview_path = Path(__file__).parent / "preview.html"
            preview_path.write_text(html, encoding="utf-8")
            add_log("success", f"미리보기 생성 완료 ({len(articles)}건)")
        except Exception as e:
            add_log("error", f"오류: {e}")

    t = threading.Thread(target=_run)
    t.start()
    return jsonify({"status": "started"})


@app.route("/api/send", methods=["POST"])
def api_send():
    """뉴스 수집 + 이메일 발송"""
    def _run():
        try:
            add_log("info", "발송 준비 중...")
            from news_fetcher import fetch_construction_safety_news
            from newsletter import render_newsletter
            from email_sender import send_newsletter

            keyword = os.getenv("NEWS_KEYWORD", "건설안전")
            count = int(os.getenv("NEWS_COUNT", "20"))
            articles = fetch_construction_safety_news(keyword, count)
            add_log("info", f"뉴스 수집 완료: {len(articles)}건")

            if not articles:
                add_log("warn", "수집된 뉴스가 없어 발송을 중단합니다.")
                return

            html = render_newsletter(articles)
            preview_path = Path(__file__).parent / "preview.html"
            preview_path.write_text(html, encoding="utf-8")

            send_newsletter(html)
            recipients = os.getenv("RECIPIENTS", "")
            add_log("success", f"발송 완료 → {recipients}")
        except Exception as e:
            add_log("error", f"발송 실패: {e}")

    t = threading.Thread(target=_run)
    t.start()
    return jsonify({"status": "started"})


@app.route("/api/logs")
def api_logs():
    with _log_lock:
        return jsonify(list(_logs))


@app.route("/api/settings", methods=["GET"])
def api_get_settings():
    return jsonify(_load_settings())


@app.route("/api/settings", methods=["POST"])
def api_save_settings():
    data = request.get_json()
    env_path = Path(__file__).parent / ".env"

    # .env 파일이 없으면 생성
    if not env_path.exists():
        env_path.touch()

    fields = ["GMAIL_USER", "GMAIL_APP_PASSWORD", "RECIPIENTS", "NEWS_KEYWORD", "NEWS_COUNT"]
    for field in fields:
        if field in data:
            set_key(str(env_path), field, str(data[field]))

    load_dotenv(override=True)
    add_log("info", "설정이 저장되었습니다.")
    return jsonify({"status": "saved"})


@app.route("/api/news-count")
def api_news_count():
    """현재 설정 기준으로 수집 가능한 기사 수 조회"""
    try:
        from news_fetcher import fetch_construction_safety_news
        keyword = os.getenv("NEWS_KEYWORD", "건설안전")
        articles = fetch_construction_safety_news(keyword, 100)
        return jsonify({"count": len(articles), "keyword": keyword})
    except Exception as e:
        return jsonify({"count": 0, "error": str(e)})


# ─── 헬퍼 ────────────────────────────────────────────────────

def _load_settings() -> dict:
    return {
        "GMAIL_USER": os.getenv("GMAIL_USER", ""),
        "GMAIL_APP_PASSWORD": os.getenv("GMAIL_APP_PASSWORD", ""),
        "RECIPIENTS": os.getenv("RECIPIENTS", ""),
        "NEWS_KEYWORD": os.getenv("NEWS_KEYWORD", "건설안전"),
        "NEWS_COUNT": os.getenv("NEWS_COUNT", "20"),
    }


if __name__ == "__main__":
    print("건설안전 뉴스레터 UI 시작: http://localhost:5000")
    app.run(debug=False, host="0.0.0.0", port=5000)
