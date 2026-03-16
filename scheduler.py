"""
매주 월요일 오전 9시에 뉴스레터를 자동 발송하는 스케줄러.
실행: python scheduler.py
"""
import schedule
import time
from datetime import datetime

from main import run


def job():
    print(f"\n{'='*50}")
    print(f"스케줄 실행: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{'='*50}")
    try:
        run()
    except Exception as e:
        print(f"오류 발생: {e}")


if __name__ == "__main__":
    print("건설안전 뉴스레터 스케줄러 시작")
    print("매주 월요일 오전 09:00 발송 예약됨")
    print("종료하려면 Ctrl+C를 누르세요.\n")

    schedule.every().monday.at("09:00").do(job)

    # 시작 시 1회 즉시 실행 여부 선택 (주석 해제 시 즉시 1회 실행)
    # job()

    while True:
        schedule.run_pending()
        time.sleep(60)
