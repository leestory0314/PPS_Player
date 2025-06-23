# ---------------------------------------
# Module: database.py
# 위치: PPS_Player/core/
# 목적: DB 접근 / 상태 저장 및 조회
# ---------------------------------------
# Version History
# v1.6.0 - 2025.06.11 - conn.row_factory 적용 (Row → dict 스타일 일관 적용)
# v1.5.0 - 2025.06.11 - get_latest_table_status() 중복 제거 쿼리 적용 (테이블별 최신 1건만)
# v1.4.0 - 2025.06.11 - scraped_at 포맷 변경 (datetime string 비교 안전화 적용), remaining_time 정수 보장 적용
# v1.3.0 - 2025.06.11 - get_latest_table_status() dict 반환 구조 적용 (StatusWidget 안정화 대응)
# v1.2.0 - 2025.06.11 - delete_old_status() 추가 적용
# v1.1.0 - 2025.06.10 - get_latest_table_status() scraped_at 필터링 적용
# v1.0.0 - 2025.06.09 - Database 초기 구성
# ---------------------------------------

import sqlite3
import os
from datetime import datetime, timedelta

from PPS_Player.core.constants import STATUS_DB_PATH
from PPS_Player.common.logger import setup_logger
from PPS_Player.config.settings import CONFIG

logger = setup_logger("database", CONFIG["log_dirs"]["player"])

# DB 연결 함수
def get_connection():
    try:
        conn = sqlite3.connect(STATUS_DB_PATH)
        # ✅ dict 형식으로 반환 (Row 객체)
        conn.row_factory = sqlite3.Row
        return conn
    except sqlite3.OperationalError as e:
        logger.error(f"❌ DB 연결 실패: {e}")
        raise

# 상태 저장 함수
def insert_status(store_id, table_name, user_name, start_time, end_time, remaining_time, status):
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS table_status (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                store_id TEXT,
                table_name TEXT,
                user_name TEXT,
                start_time TEXT,
                end_time TEXT,
                remaining_time INTEGER,
                status TEXT,
                scraped_at TEXT
            )
        """)

        conn.execute("""
            INSERT INTO table_status (
                store_id, table_name, user_name, start_time, end_time, remaining_time, status, scraped_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (store_id, table_name, user_name, start_time, end_time, remaining_time, status, now))

        conn.commit()

        logger.info(f"✅ 상태 저장 완료: {table_name}, 사용자: {user_name}, 잔여: {remaining_time}분, 시각: {now}")

# 상태 삭제 함수 (최근 2분 데이터 제외)
def delete_old_status():
    threshold_time = datetime.now() - timedelta(minutes=2)
    threshold_str = threshold_time.strftime("%Y-%m-%d %H:%M:%S")

    with get_connection() as conn:
        cursor = conn.execute("""
            DELETE FROM table_status
            WHERE scraped_at < ?
        """, (threshold_str,))

        deleted_count = cursor.rowcount
        conn.commit()

        logger.info(f"🗑️ 오래된 상태 {deleted_count}건 삭제됨")

# 최신 상태 조회 (테이블별 최신 1건, dict 형태 반환)
def get_latest_table_status():
    threshold_time = datetime.now() - timedelta(minutes=2)
    threshold_str = threshold_time.strftime("%Y-%m-%d %H:%M:%S")

    with get_connection() as conn:
        cursor = conn.execute("""
            SELECT ts.table_name, ts.user_name, ts.start_time, ts.end_time, ts.remaining_time, ts.status, ts.scraped_at
            FROM table_status ts
            INNER JOIN (
                SELECT table_name, MAX(scraped_at) AS max_scraped_at
                FROM table_status
                WHERE scraped_at >= ?
                GROUP BY table_name
            ) latest ON ts.table_name = latest.table_name AND ts.scraped_at = latest.max_scraped_at
            ORDER BY ts.remaining_time ASC
        """, (threshold_str,))

        rows = cursor.fetchall()

        result = []
        for row in rows:
            result.append({
                "table_name": row["table_name"],
                "user_name": row["user_name"],
                "start_time": row["start_time"],
                "end_time": row["end_time"],
                "remaining_time": int(row["remaining_time"] or 0),
                "status": row["status"],
                "scraped_at": row["scraped_at"],
            })

        return result
