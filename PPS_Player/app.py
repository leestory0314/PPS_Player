# ---------------------------------------
# Module: app.py
# 위치: PPS_Player/
# 목적: PPS_Player 실행 진입점 - 등록 여부 확인 및 메인 UI 실행
# ---------------------------------------
# Version History
# v0.4.0 - 2025.05.26 - 다중 DB 구조 대응: store_info DB 분리 적용
# v0.3.0 - 2025.05.22 - 로깅 구조 통합 및 중복 제거
# v0.1.0 - 2025.05.01 - 기본 실행 구조 구현
# ---------------------------------------

import sys
import os
import sqlite3
from PyQt6.QtWidgets import QApplication

from PPS_Player.config.register_popup import RegisterPopup
from PPS_Player.ui.ui_main_window import MainWindow
from PPS_Player.core.database import migrate_info_db, migrate_status_db
from PPS_Player.core.constants import INFO_DB_PATH
from PPS_Player.config.config_manager import ConfigManager
from PPS_Player.common.logger import setup_logger

logger = setup_logger()


def is_registered() -> bool:
    """
    sql.lite 기반 store_info에 등록 여부 확인
    """
    logger.info(f"[CHECK] 등록용 DB 경로: {INFO_DB_PATH}")

    if not os.path.exists(INFO_DB_PATH):
        logger.warning("❌ 등록 DB 없음")
        return False

    try:
        conn = sqlite3.connect(INFO_DB_PATH)
        cursor = conn.cursor()
        cursor.execute("SELECT store_uid FROM store_info LIMIT 1")
        row = cursor.fetchone()
        conn.close()

        if row and row[0].strip():
            logger.info(f"✅ 등록 정보 있음: {row[0]}")
            return True
        else:
            logger.warning("❌ 등록 정보 없음")
            return False

    except Exception as e:
        logger.exception("❌ 등록 DB 확인 중 오류")
        return False


def run_registration(app: QApplication):
    """
    등록 UI 실행 → 실패 시 종료
    """
    popup = RegisterPopup()
    result = popup.exec()
    if result != 1:
        logger.warning("❌ 등록 실패 또는 취소됨")
        sys.exit(1)


def main():
    """
    앱 진입점 - 등록 확인 후 config 로드 및 UI 실행
    """
    logger.info("▶ PPS_Player 실행 시작")
    app = QApplication(sys.argv)

    # DB 마이그레이션
    migrate_info_db()
    migrate_status_db()

    # 등록 여부 확인
    if not is_registered():
        run_registration(app)

    # config.json 로드
    try:
        config = ConfigManager().load_config()
    except Exception as e:
        logger.critical("⛔ config 로딩 실패. 앱 종료")
        sys.exit(1)

    # UI 실행
    window = MainWindow(config=config)
    window.show()
    logger.info("✅ PPS_Player UI 시작됨")
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
