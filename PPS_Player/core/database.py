# ---------------------------------------
# Module: database.py
# 위치: PPS_Player/core/
# 목적: 상태 정보 및 마킹 정보 SQLite 저장 + 마이그레이션 + 안정성 강화
# ---------------------------------------
# Version History
# v0.7.0 - 2025.05.26 - insert_status 포함 기능 통합, WAL 모드 및 재시도 포함
# v0.6.0 - 2025.05.26 - timestamp를 Python 로컬시간 기준으로 직접 저장
# v0.3.0 - 2025.05.26 - multi_user_marking 테이블 및 리트라이 로직 추가
# v0.2.0 - 2025.05.25 - connection 유틸 분리 및 에러 핸들링 강화
# v0.1.0 - 2025.05.20 - 기본 DB 저장 기능 구성
# ---------------------------------------

import sqlite3
import json
import os
import time
from datetime import datetime
from PPS_Player.common.logger import scraper_logger as logger
from PPS_Player.core.constants import INFO_DB_PATH, STATUS_DB_PATH

RETRY_COUNT = 3
RETRY_DELAY = 0.5

# ---------------------------------------
# 공통 DB Connection 유틸
# ---------------------------------------

def get_connection(db_path: str):
    conn = sqlite3.connect(db_path, timeout=5, check_same_thread=False)
    conn.execute("PRAGMA journal_mode=WAL;")
    return conn


def execute_with_retry(db_path: str, query: str, params=()):
    for attempt in range(RETRY_COUNT):
        try:
            conn = get_connection(db_path)
            cursor = conn.cursor()
            cursor.execute(query, params)
            conn.commit()
            return cursor
        except sqlite3.OperationalError as e:
            if "database is locked" in str(e):
                logger.warning(f"⚠️ DB locked - 재시도 {attempt+1}/{RETRY_COUNT}")
                time.sleep(RETRY_DELAY)
            else:
                logger.error(f"❌ DB 오류: {e}")
                raise
        finally:
            if 'conn' in locals():
                conn.close()

# ---------------------------------------
# store_info / table_status 테이블 마이그레이션
# ---------------------------------------

def migrate_info_db():
    os.makedirs(os.path.dirname(INFO_DB_PATH), exist_ok=True)
    query = """
        CREATE TABLE IF NOT EXISTS store_info (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            store_uid TEXT,
            brand_name TEXT,
            store_name TEXT,
            contact TEXT,
            logo_url TEXT
        )
    """
    execute_with_retry(INFO_DB_PATH, query)
    logger.info(f"🗂️ store_info 마이그레이션 완료: {INFO_DB_PATH}")


def migrate_status_db():
    os.makedirs(os.path.dirname(STATUS_DB_PATH), exist_ok=True)
    query = """
        CREATE TABLE IF NOT EXISTS table_status (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            store_id TEXT,
            table_name TEXT,
            user_name TEXT,
            start_time TEXT,
            end_time TEXT,
            remaining_time INTEGER,
            status TEXT,
            timestamp DATETIME
        )
    """
    execute_with_retry(STATUS_DB_PATH, query)
    logger.info(f"🗂️ table_status 마이그레이션 완료: {STATUS_DB_PATH}")

# ---------------------------------------
# 상태 데이터 저장 함수
# ---------------------------------------

def insert_status(store_id, table_name, user_name, start_time, end_time, remaining_time, status):
    """
    상태 정보를 store_data.db에 저장 (timestamp = 로컬 시간)
    """
    try:
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        query = """
            INSERT INTO table_status (
                store_id, table_name, user_name, start_time,
                end_time, remaining_time, status, timestamp
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """
        execute_with_retry(STATUS_DB_PATH, query, (
            store_id, table_name, user_name, start_time,
            end_time, remaining_time, status, timestamp
        ))
        logger.debug(f"✅ 상태 저장 완료: {table_name}, 사용자: {user_name}, 잔여: {remaining_time}분, 시각: {timestamp}")
    except Exception as e:
        logger.error(f"❌ DB 저장 실패: {e}")

# ---------------------------------------
# 다중 사용자 마킹 테이블 관리
# ---------------------------------------

def create_multi_user_marking_table():
    query = """
        CREATE TABLE IF NOT EXISTS multi_user_marking (
            user_name TEXT PRIMARY KEY,
            table_names TEXT,
            marked_at TEXT
        )
    """
    execute_with_retry(STATUS_DB_PATH, query)


def insert_marking(user_name: str, table_list: list):
    query = """
        INSERT OR REPLACE INTO multi_user_marking (user_name, table_names, marked_at)
        VALUES (?, ?, ?)
    """
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    table_json = json.dumps(table_list)
    execute_with_retry(STATUS_DB_PATH, query, (user_name, table_json, now))


def get_marking_by_user(user_name: str):
    conn = get_connection(STATUS_DB_PATH)
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT table_names FROM multi_user_marking WHERE user_name = ?", (user_name,))
        row = cursor.fetchone()
        if row:
            return {"table_names": row[0]}
        return None
    finally:
        conn.close()
