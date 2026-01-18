# ---------------------------------------
# Module: repository.py
# 위치: PPS_Player/core/scraper/
# 목적: 파싱된 상태 정보를 SQLite에 저장
# ---------------------------------------
# Version History
# v1.0.0 - 2025.06.23 - 최초 작성
# ---------------------------------------

from datetime import datetime
from PPS_Player.core.database import insert_status, delete_old_status


class StatusRepository:
    def __init__(self, db_path):
        self.db_path = db_path

    def save(self, records):
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        for row in records:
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

