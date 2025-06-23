# ui_main_window.py
# Version History
# v0.5.2 - 2025-06-11: 전체화면/일반화면 버튼 연결 및 레이아웃 정비
# v0.5.1 - 2025-06-10: 레이아웃 크기 조정 및 config 적용
# v0.5.0 - 2025-06-09: 기본 UI 구조 구성

from PyQt6.QtWidgets import QApplication, QMainWindow, QVBoxLayout, QWidget
from PyQt6.QtCore import Qt
from PPS_Player.ui.header_widget import HeaderWidget
from PPS_Player.ui.status_widget import StatusWidget
from PPS_Player.ui.media_viewer import MediaViewer
from PPS_Player.config.settings import CONFIG

class MainWindow(QMainWindow):
    def __init__(self, config=CONFIG):
        super().__init__()
        self.config = config
        self.setWindowTitle("PPS Player")
        self.setStyleSheet("background-color: black;")

        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)

        self.layout = QVBoxLayout(self.central_widget)
        self.layout.setContentsMargins(0, 0, 0, 0)
        self.layout.setSpacing(0)

        self.header = HeaderWidget()
        self.status_widget = StatusWidget()
        self.media_viewer = MediaViewer()

        self.layout.addWidget(self.header)
        self.layout.addWidget(self.status_widget)
        self.layout.addWidget(self.media_viewer)

        self.showFullScreen()

        self.header.fullscreen_button.clicked.connect(self.toggle_fullscreen)

    def toggle_fullscreen(self):
        if self.isFullScreen():
            self.showNormal()
        else:
            self.showFullScreen()
