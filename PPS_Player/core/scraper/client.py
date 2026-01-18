# ---------------------------------------
# Module: client.py
# 위치: PPS_Player/core/scraper/
# 목적: 로그인 및 Ajax HTML 데이터 수신 처리
# ---------------------------------------
# Version History
# v1.2.0 - 2025.06.23 - config 객체로 의존성 완전 주입, dashboard와 완전 분리
# v1.1.0 - 2025.06.15 - 요청 실패 예외 처리 보강 및 로그 분리
# v1.0.0 - 2025.06.14 - 기본 ScraperClient 클래스 구현
# ---------------------------------------

import requests
from PPS_Player.common.logger import setup_logger


class ScraperClient:
    def __init__(self, config):
        """
        로그인 및 Ajax 요청용 HTTP 클라이언트 초기화
        """
        self.config = config
        self.session = requests.Session()
        self.login_url = f"{self.config.base_url.rstrip('/')}/proc/proc_store_login.php"
        self.status_url = f"{self.config.base_url.rstrip('/')}/proc/ajax_use_state_audio.php"
        self.logger = setup_logger("scraper_client", config.log_dir)

    def login(self) -> bool:
        """
        서버 로그인 요청 후 성공 여부 반환
        """
        try:
            payload = {
                "store_id": self.config.store_id,
                "store_pw": self.config.store_pw,
                "store_z_idx": self.config.store_z_idx,
                "store_idx": self.config.store_idx,
                "store_id_chk": "1"
            }
            resp = self.session.post(self.login_url, data=payload)
            if resp.status_code == 200:
                self.logger.info("✅ 로그인 성공")
                return True
            else:
                self.logger.warning(f"❌ 로그인 실패: {resp.status_code}")
                return False
        except Exception as e:
            self.logger.exception(f"❌ 로그인 요청 오류: {e}")
            return False

    def fetch_html(self) -> str:
        """
        Ajax HTML 데이터 수신 (JSON 내 return_html 파싱)
        """
        try:
            resp = self.session.post(self.status_url, data={
                "store_idx": self.config.store_idx,
                "store_z_idx": self.config.store_z_idx
            })
            json_data = resp.json()
            html = json_data.get("return_html", "")
            self.logger.info("📥 상태 HTML 수신 완료")
            return html
        except Exception as e:
            self.logger.error(f"❌ Ajax 응답 파싱 실패: {e}")
            return ""