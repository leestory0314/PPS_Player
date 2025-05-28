# ---------------------------------------
# Module: dashboard_scraper.py
# 위치: PPS_Player/core/
# 목적: Ajax JSON 대시보드 파싱 → 상태 수집 및 DB 저장
# ---------------------------------------
# Version History
# v0.5.0 - 2025.05.26 - 마킹 기반 이동감지 및 상태 필터링 추가
# v0.4.0 - 2025.05.25 - JSON 기반 Ajax 응답 파싱 전환
# v0.3.0 - 2025.05.24 - HTML 파싱 로직 개선 및 유효성 검사 추가
# v0.2.0 - 2025.05.22 - 로그인 후 Ajax HTML 수신 구조 구현
# v0.1.0 - 2025.05.20 - 최초 상태 수집 구성
# ---------------------------------------

import requests
from bs4 import BeautifulSoup
from datetime import datetime, timedelta
from PPS_Player.config.settings import load_settings
from PPS_Player.common.logger import scraper_logger as logger
from PPS_Player.core.database import (
    insert_status,
    get_marking_by_user,
    insert_marking,
    create_multi_user_marking_table
)


class DashboardScraper:
    def __init__(self):
        self.config = load_settings()
        self.session = requests.Session()
        self.store_id = self.config.get("store_id")
        self.store_pw = self.config.get("store_pw")
        self.login_url = self.config.get("url") + "login"
        self.status_url = self.config.get("url") + "status/ajax"
        create_multi_user_marking_table()

    def login(self):
        resp = self.session.post(self.login_url, data={
            "store_id": self.store_id,
            "store_pw": self.store_pw
        })
        return resp.status_code == 200

    def fetch_ajax_data(self):
        try:
            resp = self.session.get(self.status_url)
            json_data = resp.json()
            html = json_data.get("return_html", "")
            logger.info("📥 상태 HTML 수신됨 (JSON 내부 return_html)")
            return html
        except Exception as e:
            logger.error(f"❌ Ajax 응답 파싱 실패: {e}")
            return ""

    def parse_table_status(self, html):
        soup = BeautifulSoup(html, "html.parser")
        rows = soup.select("tbody tr")
        parsed = []

        for row in rows:
            cols = row.find_all("td")
            if len(cols) < 6:
                logger.warning("⚠️ 필수 요소 누락: 파싱 스킵")
                continue

            table_name = cols[0].get_text(strip=True)
            user_name = cols[1].get_text(strip=True)
            start_time = cols[2].get_text(strip=True)
            end_time = cols[3].get_text(strip=True)
            remaining_str = cols[4].get_text(strip=True).replace("분", "")
            status = cols[5].get_text(strip=True)

            try:
                remaining_time = int(remaining_str)
            except:
                logger.warning(f"⚠️ 잔여 시간 변환 실패: {remaining_str}")
                continue

            parsed.append({
                "table_name": table_name,
                "user_name": user_name,
                "start_time": start_time,
                "end_time": end_time,
                "remaining_time": remaining_time,
                "status": status
            })

        return parsed

    def detect_and_mark_duplicates(self, table_data):
        """
        최초 수집 시 동일 사용자 다중 테이블 감지 → 마킹 저장
        """
        user_map = {}
        for data in table_data:
            uname = data["user_name"]
            user_map.setdefault(uname, []).append(data["table_name"])

        for uname, tables in user_map.items():
            if len(tables) > 1:
                existing = get_marking_by_user(uname)
                if not existing:
                    insert_marking(uname, tables)
                    logger.info(f"⚠️ 중복 마킹: {uname}, 테이블: {tables}")

    def fetch_and_store_status(self):
        if not self.login():
            logger.error("❌ 로그인 실패")
            return

        logger.info("✅ 로그인 성공")
        html = self.fetch_ajax_data()
        parsed_data = self.parse_table_status(html)

        if not parsed_data:
            logger.warning("📭 수신된 테이블 데이터 없음")
            return

        self.detect_and_mark_duplicates(parsed_data)

        now = datetime.now()
        saved_count = 0
        for row in parsed_data:
            # end_time + grace 2분까지 허용
            try:
                etime = datetime.strptime(row["end_time"], "%H:%M")
                etime = etime.replace(year=now.year, month=now.month, day=now.day)
            except:
                continue

            grace_time = etime + timedelta(minutes=2)
            if now > grace_time:
                continue

            insert_status(
                store_id=self.config.get("store_id"),
                table_name=row["table_name"],
                user_name=row["user_name"],
                start_time=row["start_time"],
                end_time=row["end_time"],
                remaining_time=row["remaining_time"],
                status=row["status"]
            )
            saved_count += 1

        logger.info(f"✅ {saved_count}개의 상태 데이터 저장됨")
