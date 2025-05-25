# ---------------------------------------
# Module: dashboard_scraper.py
# 위치: PPS_Player/core/
# 목적: Ajax JSON 기반 상태 추출 후 DB 저장
# ---------------------------------------
# Version History
# v0.7.0 - 2025.05.26 - start_time/end_time ISO 포맷 변환 저장 적용
# v0.6.0 - 2025.05.26 - HTML 파싱 제거 → JSON 기반 파싱 구조 전환
# v0.5.0 - 2025.05.25 - HTML 구조 대응 파서 개선
# ---------------------------------------

import requests
from bs4 import BeautifulSoup
from datetime import datetime
import time

from PPS_Player.config.config_manager import ConfigManager
from PPS_Player.core.database import insert_status
from PPS_Player.common.logger import scraper_logger as logger
from PPS_Player.core.constants import STATUS_DB_PATH


class DashboardScraper:
    def __init__(self, config: dict):
        """
        scraper 초기화 및 session 구성
        """
        self.config = config
        self.session = requests.Session()
        self.base_url = config.get("url", "https://taggugo.kr/dashboard/").rstrip("/")
        logger.debug(f"📂 Scraper 대상 DB 경로: {STATUS_DB_PATH}")

    def login(self) -> bool:
        """
        웹 대시보드 로그인 수행
        """
        try:
            store_id = self.config["store_id"]
            store_pw = self.config["store_pw"]
            store_z_idx = self.config["store_z_idx"]

            zone_url = f"{self.base_url}/proc/store_zone_options.php"
            zone_res = self.session.get(zone_url, params={"store_id": store_id}, timeout=10)
            zone_res.raise_for_status()

            login_url = f"{self.base_url}/proc/proc_store_login.php"
            payload = {
                "store_id": store_id,
                "store_zone": store_z_idx,
                "store_pw": store_pw,
                "store_id_chk": "1"
            }
            login_res = self.session.post(login_url, data=payload, timeout=10)
            login_res.raise_for_status()

            logger.info("✅ 로그인 성공")
            return True

        except Exception as e:
            logger.warning(f"❌ 로그인 처리 중 오류 발생: {e}")
            return False

    def fetch_and_store_status(self):
        """
        Ajax JSON 응답으로 상태 HTML을 수신하고 필요한 정보 추출 후 DB 저장
        """
        if not self.login():
            return

        ajax_url = f"{self.base_url}/proc/ajax_use_state_audio.php"
        try:
            res = self.session.post(ajax_url, data={
                "store_idx": self.config["store_idx"],
                "store_z_idx": self.config["store_z_idx"]
            }, timeout=10)
            res.raise_for_status()

            data = res.json()
            logger.debug(f"📦 JSON 응답 수신: keys={list(data.keys())}, count={data.get('count')}")

            if "return_html" not in data or not data["return_html"].strip():
                logger.warning("⚠️ return_html 필드 없음 또는 빈 문자열")
                return

            html = data["return_html"]
            logger.info("📥 상태 HTML 수신됨 (JSON 내부 return_html)")

        except Exception as e:
            logger.error(f"❌ Ajax JSON 요청 실패: {e}")
            return

        soup = BeautifulSoup(html, "html.parser")
        containers = soup.select("div.tr-fx-nw.tr-fxstr.tr-fx-c")

        saved = 0
        for box in containers:
            try:
                table_name_tag = box.select_one("div.f-40.bold")
                remain_time_tag = box.select_one("div.f-60.f-c1.strong")
                user_info_spans = box.select("div.bw-lg-6 span")

                if not (table_name_tag and remain_time_tag and len(user_info_spans) >= 6):
                    logger.warning("⚠️ 필수 요소 누락: 파싱 스킵")
                    continue

                table_name = table_name_tag.text.strip()
                user_name = user_info_spans[1].text.strip()
                start_raw = user_info_spans[3].text.strip()  # e.g. "05.26 00:41"
                end_raw = user_info_spans[5].text.strip()
                remain_text = remain_time_tag.text.strip()

                # 날짜 변환 → ISO 포맷
                now_year = datetime.now().year
                start_time = datetime.strptime(f"{now_year}.{start_raw}", "%Y.%m.%d %H:%M").isoformat()
                end_time = datetime.strptime(f"{now_year}.{end_raw}", "%Y.%m.%d %H:%M").isoformat()

                remaining_min = int(''.join(filter(str.isdigit, remain_text)))

                insert_status(
                    store_id=self.config["store_id"],
                    table_name=table_name,
                    user_name=user_name,
                    start_time=start_time,
                    end_time=end_time,
                    remaining_time=remaining_min,
                    status="playing"
                )
                saved += 1

            except Exception as e:
                logger.warning(f"⚠️ 상태 파싱 실패: {e}")

        logger.info(f"✅ {saved}개의 상태 데이터 저장됨")


if __name__ == "__main__":
    config = ConfigManager().load_config()
    scraper = DashboardScraper(config)

    while True:
        now = datetime.now().strftime("%H:%M:%S")
        logger.info(f"📡 상태 수집 시도: {now}")
        scraper.fetch_and_store_status()
        time.sleep(config.get("polling_interval", 5))
