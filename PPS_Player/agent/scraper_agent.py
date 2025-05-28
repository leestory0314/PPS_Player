# ---------------------------------------
# Module: scraper_agent.py
# 위치: PPS_Player/agent/
# 목적: 상태 수집 루프 실행 (로그 + 예외 대응 포함)
# ---------------------------------------
# Version History
# v0.4.1 - 2025.05.26 - STATUS_DB_PATH 디버깅 로그 추가
# v0.4.0 - 2025.05.26 - 루프 안전성 개선 및 로그 간소화
# v0.3.0 - 2025.05.24 - scraper_logger 통합 및 config 로딩 구조 개선
# v0.2.0 - 2025.05.22 - 최초 상태 수집 루프 구성
# ---------------------------------------

import time
from datetime import datetime
from PPS_Player.core.dashboard_scraper import DashboardScraper
from PPS_Player.config.settings import load_settings
from PPS_Player.common.logger import scraper_logger as logger
from PPS_Player.core.constants import STATUS_DB_PATH


def run_scraper():
    logger.info("▶ Scraper Agent 실행 시작")

    config = load_settings()
    interval = config.get("polling_interval", 30)
    scraper = DashboardScraper()

    logger.info("🔁 Scraper Agent 루프 시작")
    logger.info(f"⏱️ 상태 수집 주기: {interval}초")
    logger.debug(f"📁 STATUS_DB 경로: {STATUS_DB_PATH}")

    while True:
        try:
            now = datetime.now().strftime("%H:%M:%S")
            logger.info(f"📡 상태 수집 시도: {now}")
            scraper.fetch_and_store_status()
        except Exception as e:
            logger.error(f"❌ Scraper 실행 중 예외 발생: {e}")
        finally:
            time.sleep(interval)


if __name__ == "__main__":
    run_scraper()
