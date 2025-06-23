# ---------------------------------------
# Module: register_popup.py
# 위치: PPS_Player/config/
# 목적: 관리자 등록 팝업 처리
# ---------------------------------------
# Version History
# v1.2.0 - 2025.05.29 - DB 상수 경로 통합, 로거 구조 적용
# v1.1.0 - 2025.05.25 - 이벤트 핸들링 정비
# v1.0.0 - 2025.05.20 - 최초 작성
# ---------------------------------------

from PyQt6.QtWidgets import QDialog, QVBoxLayout, QLabel, QLineEdit, QPushButton, QMessageBox

from PPS_Player.core.constants import INFO_DB_PATH
from PPS_Player.common.logger import setup_logger

import sqlite3

logger = setup_logger("popup", INFO_DB_PATH.parent / "logs")


class RegisterPopup(QDialog):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("지점 등록")
        self.setFixedSize(300, 180)
        self._init_ui()


    def _init_ui(self):
        layout = QVBoxLayout()

        self.store_id_input = QLineEdit()
        self.store_pw_input = QLineEdit()
        self.store_pw_input.setEchoMode(QLineEdit.EchoMode.Password)

        layout.addWidget(QLabel("스토어 ID"))
        layout.addWidget(self.store_id_input)
        layout.addWidget(QLabel("패스워드"))
        layout.addWidget(self.store_pw_input)

        btn = QPushButton("등록")
        btn.clicked.connect(self._register_store)
        layout.addWidget(btn)

        self.setLayout(layout)


    def _register_store(self):
        store_id = self.store_id_input.text().strip()
        store_pw = self.store_pw_input.text().strip()

        if not store_id or not store_pw:
            QMessageBox.warning(self, "오류", "ID/PW를 모두 입력하세요")
            return

        try:
            conn = sqlite3.connect(INFO_DB_PATH)
            cursor = conn.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS store_info (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    store_id TEXT,
                    store_pw TEXT
                )
            """)
            cursor.execute("INSERT INTO store_info (store_id, store_pw) VALUES (?, ?)", (store_id, store_pw))
            conn.commit()
            conn.close()
            logger.info(f"✅ 등록 완료: {store_id}")
            QMessageBox.information(self, "성공", "등록이 완료되었습니다")
            self.accept()

        except Exception as e:
            logger.error(f"❌ 등록 실패: {e}")
            QMessageBox.critical(self, "DB 오류", str(e))
