# ---------------------------------------
# Module: scraper_agent.py
# 위치: PPS_Player/agent/
# 목적: 상태 수집 Agent 루프 및 로깅 실행
# ---------------------------------------
# Version History
# v1.4.0 - 2025.06.03 - CONFIG 및 logger 일원화, import 경로 정비
# v1.3.0 - 2025.05.28 - 루프 및 polling 주기 config 적용
# v1.2.0 - 2025.05.26 - 에러 복구 및 로그 출력 보강
# v1.1.0 - 2025.05.24 - 상태 수집 반복 로직 작성
# v1.0.0 - 2025.05.20 - 최초 작성
# ---------------------------------------

import time
from datetime import datetime

from PPS_Player.core.dashboard_scraper import DashboardScraper
from PPS_Player.common.logger import setup_logger
from PPS_Player.config.settings import CONFIG


logger = setup_logger("scraper", CONFIG["log_dirs"]["scraper"])


def run():
    polling_interval = CONFIG.get("polling_interval", 30)
    logger.info("▶ Scraper Agent 실행 시작")
    logger.info("🔁 Scraper Agent 루프 시작")
    logger.info(f"⏱️ 상태 수집 주기: {polling_interval}초")

    scraper = DashboardScraper()

    while True:
        now = datetime.now().strftime("%H:%M:%S")
        logger.info(f"📡 상태 수집 시도: {now}")
        scraper.fetch_and_store_status()
        time.sleep(polling_interval)


if __name__ == "__main__":
    run()
