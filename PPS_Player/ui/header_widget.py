# header_widget.py
# Version History
# v0.5.2 - 2025-06-11: 버튼 동작 수정 및 config 색상 반영
# v0.5.1 - 2025-06-10: 버튼 추가 및 위치 조정
# v0.5.0 - 2025-06-09: 기본 헤더 UI 구성

from PyQt6.QtWidgets import QWidget, QHBoxLayout, QLabel, QPushButton
from PyQt6.QtGui import QPixmap, QFont
from PyQt6.QtCore import Qt
from PPS_Player.config.settings import CONFIG

class HeaderWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.config = CONFIG
        self.setFixedHeight(self.config.get("header_height", 30))
        self.setStyleSheet(f"background-color: {self.config.get('header_bg_color', '#111')};")

        layout = QHBoxLayout(self)
        layout.setContentsMargins(10, 0, 10, 0)
        layout.setSpacing(10)

        logo_path = self.config.get("header_logo_path", "")
        if logo_path:
            logo = QLabel()
            logo_pixmap = QPixmap(logo_path)
            logo.setPixmap(logo_pixmap.scaledToHeight(self.config.get("header_height", 30) - 4))
            layout.addWidget(logo)

        message = QLabel(self.config.get("header_message_text", ""))
        message.setStyleSheet(f"color: {self.config.get('header_text_color', '#fff')};")
        message.setAlignment(Qt.AlignmentFlag.AlignCenter)
        message.setFont(QFont(self.config.get("header_font", "Arial"), self.config.get("header_font_size", 14)))
        layout.addWidget(message, stretch=1)

        self.fullscreen_button = QPushButton("🔳")
        self.fullscreen_button.setFixedSize(30, 30)
        layout.addWidget(self.fullscreen_button)
