# status_widget.py
# Version History
# v0.5.2 - 2025-06-11: 중복 제거 및 레이아웃 2x3 배열, 글자 스타일 정비
# v0.5.1 - 2025-06-10: 카드 레이아웃 수정, 데이터 표시 조정
# v0.5.0 - 2025-06-09: 기본 상태 위젯 구현

from PyQt6.QtWidgets import QWidget, QGridLayout, QLabel
from PyQt6.QtCore import QTimer, Qt
from PPS_Player.core.database import get_latest_table_status
from PPS_Player.config.settings import CONFIG

class StatusWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.config = CONFIG
        self.grid = QGridLayout(self)
        self.grid.setSpacing(20)
        self.setStyleSheet("background-color: black;")

        self.refresh_timer = QTimer(self)
        self.refresh_timer.timeout.connect(self.refresh)
        self.refresh_timer.start(10000)

        self.refresh()

    def refresh(self):
        while self.grid.count():
            child = self.grid.takeAt(0)
            if child.widget():
                child.widget().deleteLater()

        data = get_latest_table_status()
        shown = set()
        if data:
            filtered = []
            for row in data:
                key = (row[1], row[2], row[4])
                if key not in shown:
                    shown.add(key)
                    filtered.append(row)

            if not filtered:
                self._show_empty_label()
                return

            for i, row in enumerate(filtered[:6]):
                card = self._create_card(row)
                self.grid.addWidget(card, i // 2, i % 2)
        else:
            self._show_empty_label()

    def _show_empty_label(self):
        label = QLabel("이용 중인 테이블이 없습니다")
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        label.setStyleSheet("color: white; font-size: 32px;")
        self.grid.addWidget(label, 0, 0, 1, 2)

    def _create_card(self, row):
        table_name = row[1]
        user_name = row[2]
        start_time = row[3][5:16]  # MM-DD HH:MM
        end_time = row[4][5:16]
        status = row[5]
        remain_min = row[6]

        label = QLabel()
        label.setStyleSheet("background-color: #333; border-radius: 12px; padding: 12px; color: white;")
        html = f"""
        <div style='font-size: 28px; font-weight: bold;'>{table_name}</div>
        <div style='font-size: 20px;'>{user_name}</div>
        <div style='margin-top: 10px; font-size: 18px;'>시작 {start_time}</div>
        <div style='font-size: 18px;'>종료 {end_time}</div>
        <div style='font-size: 24px; color: #00ccff; margin-top: 12px;'>
        {"종료" if status == "ended" else f"{remain_min}분 남음"}
        </div>
        """
        label.setTextFormat(Qt.TextFormat.RichText)
        label.setText(html)
        return label
