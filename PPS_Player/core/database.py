# ---------------------------------------
# Module: database.py
# 위치: PPS_Player/core/
# 목적: 다중 SQLite DB 초기화 및 데이터 저장
# ---------------------------------------
# Version History
# v0.5.0 - 2025.05.26 - INFO/STATUS DB 분리 및 함수 모듈화
# v0.4.0 - 2025.05.25 - DB 경로 상수 적용 및 로그 강화
# v0.3.0 - 2025.05.24 - table_status 구조 기반 리팩토링
# v0.1.0 - 2025.05.01 - store_info 테이블 구성
# ---------------------------------------

import sqlite3
import os
from PPS_Player.core.constants import INFO_DB_PATH, STATUS_DB_PATH
from PPS_Player.common.logger import scraper_logger as logger


def migrate_info_db():
    """
    sql.lite - store_info 테이블 생성
    """
    os.makedirs(os.path.dirname(INFO_DB_PATH), exist_ok=True)
    conn = sqlite3.connect(INFO_DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS store_info (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        store_uid TEXT,
        brand_name TEXT,
        store_name TEXT,
        contact TEXT,
        logo_url TEXT
    )
    """)

    conn.commit()
    conn.close()
    logger.info(f"🗂️ store_info 마이그레이션 완료: {INFO_DB_PATH}")


def migrate_status_db():
    """
    store_data.db - table_status 테이블 생성
    """
    os.makedirs(os.path.dirname(STATUS_DB_PATH), exist_ok=True)
    conn = sqlite3.connect(STATUS_DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS table_status (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        store_id TEXT,
        table_name TEXT,
        user_name TEXT,
        start_time TEXT,
        end_time TEXT,
        remaining_time INTEGER,
        status TEXT,
        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
    )
    """)

    conn.commit()
    conn.close()
    logger.info(f"🗂️ table_status 마이그레이션 완료: {STATUS_DB_PATH}")


def insert_status(store_id, table_name, user_name, start_time, end_time, remaining_time, status):
    """
    상태 정보를 store_data.db에 저장
    """
    conn = None
    try:
        conn = sqlite3.connect(STATUS_DB_PATH)
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO table_status (
                store_id, table_name, user_name, start_time,
                end_time, remaining_time, status
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            store_id, table_name, user_name, start_time,
            end_time, remaining_time, status
        ))

        conn.commit()
        logger.debug(f"✅ 상태 저장 완료: {table_name}, 사용자: {user_name}, 잔여: {remaining_time}분")

    except Exception as e:
        logger.error(f"❌ DB 저장 실패: {e}")

    finally:
        if conn:
            conn.close()
