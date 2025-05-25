# ---------------------------------------
# Module: constants.py
# 위치: PPS_Player/core/
# 목적: 공통 경로 및 DB 역할별 경로 정의
# ---------------------------------------
# Version History
# v0.2.0 - 2025.05.26 - 다중 DB 구조 반영 (store / status 분리)
# v0.1.0 - 2025.05.25 - 기본 경로 구성
# ---------------------------------------

import os
import sys

if getattr(sys, 'frozen', False):
    BASE_DIR = os.path.dirname(sys.executable)
else:
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DATA_DIR = os.path.join(BASE_DIR, "data")

INFO_DB_PATH = os.path.join(DATA_DIR, "sql.lite")         # store_info 전용
STATUS_DB_PATH = os.path.join(DATA_DIR, "store_data.db")  # table_status 전용
