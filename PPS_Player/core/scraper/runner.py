# ---------------------------------------
# Module: runner.py
# 위치: PPS_Player/core/scraper/
# 목적: 클라이언트 + 파서 + 저장소 조합으로 1회 실행 제어
# ---------------------------------------
# Version History
# v1.0.0 - 2025.06.23 - 최초 작성
# ---------------------------------------

from core.scraper.client import ScraperClient
from core.scraper.parser import StatusParser
from core.scraper.repository import StatusRepository


class ScraperRunner:
    def __init__(self, config):
        self.client = ScraperClient(config)
        self.parser = StatusParser()
        self.repo = StatusRepository(config.db_path)

    def run_once(self):
        """
        로그인, 상태 수신, 파싱, 저장까지 전체 1사이클 실행
        """
        if not self.client.login():
            return

        html = self.client.fetch_html()
        data = self.parser.parse(html)

        if data:
            self.repo.save(data)
