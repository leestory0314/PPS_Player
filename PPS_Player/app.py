# ---------------------------------------
# Module: app.py
# 위치: PPS_Player/
# 목적: PPS_Player UI 프로그램 실행 진입점
# ---------------------------------------
# Version History
# v1.2.0 - 2025-06-11 - windowHandle().setScreen() 오류 해결 / 화면 전환 순서 수정
# v1.1.0 - 2025-06-10 - 확장 모니터 자동 감지 / F11 전체화면 지원 추가
# v1.0.0 - 2025-06-09 - 최초 구성
# ---------------------------------------

import sys
from PyQt6.QtWidgets import QApplication
from PyQt6.QtGui import QScreen
from PPS_Player.ui.ui_main_window import MainWindow
from PPS_Player.config.settings import CONFIG
from PPS_Player.common.logger import setup_logger

logger = setup_logger("player", CONFIG["log_dirs"]["player"])

def main():
    logger.info("▶ PPS_Player UI 앱 실행 시작")

    app = QApplication(sys.argv)

    # 모니터 정보 확인
    screens = app.screens()
    logger.info(f"🖥️ 모니터 갯수: {len(screens)}")

    # 기본 primaryScreen으로 초기 설정
    target_screen = app.primaryScreen()
    if len(screens) > 1:
        target_screen = screens[1]  # 두번째 모니터 사용
        logger.info(f"➡️ 확장 모니터 사용: {target_screen.name()}")
    else:
        logger.info(f"➡️ 주모니터 사용: {target_screen.name()}")

    # MainWindow 생성 및 표시
    window = MainWindow(config=CONFIG)
    window.show()  # 먼저 show() 호출해야 windowHandle() 사용 가능

    # windowHandle().setScreen() 순서 수정
    if window.windowHandle():
        window.windowHandle().setScreen(target_screen)
        logger.info(f"✅ 화면 이동 완료 - {target_screen.name()}")
    else:
        logger.warning("⚠️ windowHandle()가 None 입니다. setScreen() 건너뜁니다.")

    # 앱 이벤트 루프 실행
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
