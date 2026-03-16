from jinja2 import Environment, FileSystemLoader, select_autoescape
from datetime import datetime
from pathlib import Path


def render_newsletter(articles: list[dict]) -> str:
    """기사 목록을 받아 HTML 뉴스레터 문자열을 반환."""
    template_dir = Path(__file__).parent / "templates"
    env = Environment(
        loader=FileSystemLoader(str(template_dir)),
        autoescape=select_autoescape(["html"]),
    )
    template = env.get_template("newsletter.html")

    now = datetime.now()
    html = template.render(
        articles=articles,
        article_count=len(articles),
        issue_date=now.strftime("%Y년 %m월 %d일"),
        year=now.year,
    )
    return html


if __name__ == "__main__":
    # 테스트용 더미 데이터
    dummy = [
        {
            "title": "건설현장 안전관리 강화 방안 발표",
            "link": "https://example.com/1",
            "source": "안전신문",
            "published_str": "2026-03-15",
            "summary": "고용노동부는 건설현장 중대재해 감소를 위한 안전관리 강화 방안을 발표했다.",
        },
        {
            "title": "중대재해처벌법 적용 사례 증가",
            "link": "https://example.com/2",
            "source": "건설경제",
            "published_str": "2026-03-10",
            "summary": "중대재해처벌법 시행 이후 건설업계 안전 투자가 확대되고 있다.",
        },
    ]
    html = render_newsletter(dummy)
    output_path = Path(__file__).parent / "preview.html"
    output_path.write_text(html, encoding="utf-8")
    print(f"미리보기 파일 생성: {output_path}")
