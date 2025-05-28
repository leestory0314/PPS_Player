# ---------------------------------------
# Module: multi_user_tracker.py
# 위치: PPS_Player/core/
# 목적: 동일 사용자 다중 테이블 예약 마킹 및 이동 감지
# ---------------------------------------
# Version History
# v0.1.0 - 2025.05.26 - 최초 구현 (마킹 저장 및 이동 감지)
# ---------------------------------------

import json
from datetime import datetime
from typing import List, Dict
from PPS_Player.core.database import insert_marking, get_marking_by_user
from PPS_Player.common.logger import scraper_logger as logger


def mark_multi_reservation(users: List[Dict]):
    """
    동일 user_name 이 여러 테이블에 존재할 경우 최초 시점에 마킹 저장
    - DB에 저장되며 이후 이동 판별에 활용됨
    """
    user_table_map = {}

    for row in users:
        user = row["user_name"]
        user_table_map.setdefault(user, set()).add(row["table_name"])

    for user, tables in user_table_map.items():
        if len(tables) >= 2 and not get_marking_by_user(user):
            insert_marking(user, list(tables))
            logger.info(f"🔖 다중 예약 마킹됨: {user} → {list(tables)}")


def is_table_moved(user_name: str, current_table: str) -> bool:
    """
    현재 테이블이 기존 마킹에 포함되지 않았다면 이동한 것으로 판단
    """
    marking = get_marking_by_user(user_name)
    if not marking:
        return False  # 단일 예약 or 아직 마킹되지 않음

    original_tables = json.loads(marking["table_names"])
    return current_table not in original_tables
