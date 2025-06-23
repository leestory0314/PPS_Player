# ---------------------------------------
# Module: constants.py
# 위치: PPS_Player/core/
# 목적: 공통 경로 및 상수 정의
# ---------------------------------------
# Version History
# v0.1.0 - 2025.05.22 - 최초 구성
# v0.2.0 - 2025.05.25 - 로그/DB 경로 통합
# v0.3.0 - 2025.06.01 - CONFIG_PATH 추가 및 ROOT_DIR 기반 경로 통일
# ---------------------------------------

from pathlib import Path

# 루트 디렉토리 설정
ROOT_DIR = Path(__file__).resolve().parent.parent

# 설정 파일 경로
CONFIG_PATH = ROOT_DIR / "data" / "config.json"

# DB 경로
INFO_DB_PATH = ROOT_DIR / "data" / "store_info.db"
STATUS_DB_PATH = ROOT_DIR / "data" / "store_data.db"

# 로그 경로
LOG_BASE_DIR = ROOT_DIR / "logs"
LOG_PLAYER_DIR = LOG_BASE_DIR / "player"
LOG_SCRAPER_DIR = LOG_BASE_DIR / "scraper"
