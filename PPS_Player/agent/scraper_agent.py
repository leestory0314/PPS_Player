# ---------------------------------------
# Module: scraper_agent.py
# 위치: PPS_Player/agent/
# 목적: 백그라운드에서 상태 HTML 수집 → DB 저장
# ---------------------------------------
# Version History
# v0.3.0 - 2025.05.25 - DB 경로 로그 보강 및 저장 결과 확인 강화
# v0.2.0 - 2025.05.24 - scraper_logger 통합 및 config 로딩 구조 개선
# v0.1.0 - 2025.05.22 - 최초 상태 수집 루프 구성
# ---------------------------------------

import time
from datetime import datetime
from PPS_Player.core.dashboard_scraper import DashboardScraper
from PPS_Player.config.config_manager import ConfigManager
from PPS_Player.common.logger import scraper_logger as logger
from PPS_Player.core.constants import STATUS_DB_PATH



def run_scraper():
    """
    scraper agent를 주기적으로 실행하며 상태 수집 및 DB 저장 수행
    """
    logger.info("▶ Scraper Agent 실행 시작")
    logger.debug(f"📁 DB 연결 대상: {STATUS_DB_PATH}")

    config = ConfigManager().load_config()
    interval = config.get("polling_interval", 5)
    logger.info(f"⏱️ 상태 수집 주기 설정: {interval}초 (config.json)")

    logger.info("🔁 Scraper Agent 루프 시작")
    logger.info(f"⏱️ 상태 수집 주기: {interval}초")

    scraper = DashboardScraper(config)

    while True:
        now = datetime.now().strftime("%H:%M:%S")
        logger.info(f"📡 상태 수집 시도: {now}")
        scraper.fetch_and_store_status()
        time.sleep(interval)


if __name__ == "__main__":
    run_scraper()
