# ---------------------------------------
# Module: scraper_agent.py
# 위치: PPS_Player/agent/
# 목적: scraper 실행 진입점, 등록 확인 포함 예정
# ---------------------------------------
# Version History
# v2.0.0 - 2025.06.23 - 새 구조 기반 실행 진입점 정리
# ---------------------------------------

from core.scraper.runner import ScraperRunner
from config.agent_config import load_config


def main():
    config = load_config()
    runner = ScraperRunner(config)
    runner.run_once()


if __name__ == "__main__":
    main()
