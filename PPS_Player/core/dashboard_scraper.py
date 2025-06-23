# ---------------------------------------
# Module: dashboard_scraper.py
# 위치: PPS_Player/core/
# 목적: Ajax JSON 대시보드 파싱 → 상태 수집 및 DB 저장
# ---------------------------------------
# Version History
# v1.1.0 - 2025.06.11 - status_url 복원 적용 (proc/ajax_use_state_audio.php)
# v1.0.0 - 2025.06.11 - login() URL 복원 / payload 정상화 적용 (proc_store_login.php)
# v0.9.0 - 2025.06.10 - parse_table_status() selector 개선 → div 기반 구조 대응 적용
# v0.8.0 - 2025.06.08 - login 구조 개선
# v0.7.0 - 2025.06.07 - get_latest_table_status 연동 정상화
# v0.6.0 - 2025.06.05 - parse_table_status 개선 / 진행중 기준 대응
# v0.5.0 - 2025.05.26 - 마킹 기반 이동감지 및 상태 필터링 추가
# v0.4.0 - 2025.05.25 - JSON 기반 Ajax 응답 파싱 전환
# v0.3.0 - 2025.05.24 - HTML 파싱 로직 개선 및 유효성 검사 추가
# v0.2.0 - 2025.05.22 - 로그인 후 Ajax HTML 수신 구조 구현
# v0.1.0 - 2025.05.20 - 최초 상태 수집 구성
# ---------------------------------------

import requests
from bs4 import BeautifulSoup
from datetime import datetime, timedelta

from PPS_Player.config.settings import CONFIG
from PPS_Player.common.logger import setup_logger
from PPS_Player.core.database import insert_status, delete_old_status

logger = setup_logger("scraper", CONFIG["log_dirs"]["scraper"])


class DashboardScraper:
    def __init__(self):
        self.config = CONFIG
        self.session = requests.Session()
        self.store_id = self.config.get("store_id")
        self.store_pw = self.config.get("store_pw")

        # ✅ 로그인 URL 복원
        self.login_url = self.config.get("url").rstrip("/") + "/proc/proc_store_login.php"

        # ✅ status_url 복원 적용
        self.status_url = self.config.get("url").rstrip("/") + "/proc/ajax_use_state_audio.php"

    def login(self):
        try:
            payload = {
                "store_id": self.store_id,
                "store_pw": self.store_pw,
                "store_z_idx": self.config.get("store_z_idx"),
                "store_idx": self.config.get("store_idx"),
                "store_id_chk": "1"
            }

            resp = self.session.post(self.login_url, data=payload)

            if resp.status_code == 200:
                logger.info("✅ 로그인 성공")
                return True
            else:
                logger.warning(f"❌ 로그인 실패: {resp.status_code}")
                return False

        except Exception as e:
            logger.exception(f"❌ 로그인 요청 오류: {e}")
            return False

    def fetch_ajax_data(self):
        try:
            resp = self.session.post(self.status_url, data={
                "store_idx": self.config.get("store_idx"),
                "store_z_idx": self.config.get("store_z_idx")
            })

            json_data = resp.json()
            html = json_data.get("return_html", "")
            logger.info("📥 상태 HTML 수신됨 (JSON 내부 return_html)")
            return html

        except Exception as e:
            logger.error(f"❌ Ajax 응답 파싱 실패: {e}")
            return ""

    def parse_table_status(self, html):
        soup = BeautifulSoup(html, "html.parser")

        rows = soup.select("div.tr-fx-nw.tr-fxstr.tr-fx-c")

        parsed = []

        for box in rows:
            try:
                table_name_tag = box.select_one("div.f-40.bold")
                user_info_spans = box.select("div.bw-lg-6 span")

                remain_time_tag = None
                time_blocks = box.select("div.bw-lg-3.tr-fxc.bw-aln-c div")
                for div in time_blocks:
                    text = div.get_text(strip=True)
                    if "분" in text:
                        remain_time_tag = div
                        break

                if not (table_name_tag and remain_time_tag and len(user_info_spans) >= 6):
                    continue

                table_name = table_name_tag.text.strip()
                user_name = user_info_spans[1].text.strip()
                start_raw = user_info_spans[3].text.strip()
                end_raw = user_info_spans[5].text.strip()
                remain_text = remain_time_tag.text.strip()

                now_year = datetime.now().year
                start_time = datetime.strptime(f"{now_year}.{start_raw}", "%Y.%m.%d %H:%M").strftime("%Y-%m-%d %H:%M:%S")
                end_time = datetime.strptime(f"{now_year}.{end_raw}", "%Y.%m.%d %H:%M").strftime("%Y-%m-%d %H:%M:%S")

                remaining_min = int(''.join(filter(str.isdigit, remain_text)))

                parsed.append({
                    "table_name": table_name,
                    "user_name": user_name,
                    "start_time": start_time,
                    "end_time": end_time,
                    "remaining_time": remaining_min,
                    "status": "playing"
                })

            except Exception as e:
                logger.warning(f"⚠️ 상태 파싱 실패: {e}")

        return parsed

    def fetch_and_store_status(self):
        if not self.login():
            return

        html = self.fetch_ajax_data()
        parsed_data = self.parse_table_status(html)

        if not parsed_data:
            logger.warning("📭 수신된 테이블 데이터 없음")
            return

        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        for row in parsed_data:
            insert_status(
                table_name=row["table_name"],
                user_name=row["user_name"],
                start_time=row["start_time"],
                end_time=row["end_time"],
                remaining_time=row["remaining_time"],
                status=row["status"],
                scraped_at=now
            )

        delete_old_status()

        logger.info(f"✅ {len(parsed_data)}개의 상태 데이터 저장됨")
