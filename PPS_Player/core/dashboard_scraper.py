# ---------------------------------------
# Module: dashboard_scraper.py
# 위치: PPS_Player/core/
# 목적: 현황판 HTML에서 상태 데이터 크롤링 → DB 저장
# ---------------------------------------
# Version History
# v0.2.0 - 2025.05.22 - config 기반 로그인 및 상태 파싱 로직 개선
# v0.1.0 - 2025.05.15 - 기본 크롤링 구조
# ---------------------------------------

import requests
from bs4 import BeautifulSoup
from datetime import datetime

from PPS_Player.core.database import insert_status
from PPS_Player.core.constants import DB_PATH
from PPS_Player.common.logger import setup_logger

logger = setup_logger()

class DashboardScraper:
    def __init__(self, config: dict):
        self.config = config
        self.session = requests.Session()

    def login(self) -> bool:
        login_url = "https://taggugo.kr/login"
        payload = {
            "id": self.config.get("store_id"),
            "pw": self.config.get("store_pw")
        }

        try:
            res = self.session.post(login_url, data=payload)
            if res.status_code == 200 and "dashboard" in res.text:
                logger.info("✅ 로그인 성공")
                return True
            else:
                logger.warning("❌ 로그인 실패")
                return False
        except Exception as e:
            logger.exception("❌ 로그인 요청 중 오류 발생")
            return False

    def fetch_and_store_status(self):
        """
        로그인 후 현황 페이지 접속 → HTML 파싱 → 상태 저장
        """
        if not self.login():
            return

        try:
            full_url = self.config["url"]
            params = {
                "store_idx": self.config.get("store_idx"),
                "store_z_idx": self.config.get("store_z_idx")
            }

            res = self.session.get(full_url, params=params, timeout=10)
            res.raise_for_status()
            logger.info(f"📥 현황 페이지 응답 수신: {res.url}")

            soup = BeautifulSoup(res.text, "html.parser")

            # 예시: <table id="status-table"><tr><td>Zone1</td><td>사용중</td></tr>
            rows = soup.select("table#status-table tr")
            count = 0

            for row in rows:
                cols = row.find_all("td")
                if len(cols) >= 2:
                    zone = cols[0].text.strip()
                    status = cols[1].text.strip()
                    insert_status(zone_name=zone, status_text=status)
                    count += 1

            logger.info(f"✅ {count}개의 상태 데이터 저장됨")

        except Exception as e:
            logger.exception("❌ 상태 데이터 수집 중 오류 발생")
