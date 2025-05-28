# ---------------------------------------
# Module: logger.py
# 위치: PPS_Player/common/
# 목적: 플레이어/스크래퍼 공용 로거 설정 및 파일 분리 저장
# ---------------------------------------
# Version History
# v0.5.0 - 2025.05.26 - config 기반 log retention 설정 + 로테이션 처리
# v0.4.0 - 2025.05.25 - 로그 경로 분리 및 날짜 기반 파일 저장 구조 확립
# v0.1.0 - 2025.05.01 - 로거 기본 구조 정의
# ---------------------------------------

import os
import logging
from logging.handlers import TimedRotatingFileHandler
from datetime import datetime, timedelta
from pathlib import Path
import shutil

from PPS_Player.config.settings import load_settings

# ---------------------------------------
# 기본 설정값 로드
# ---------------------------------------
CONFIG = load_settings()
RETENTION_DAYS = CONFIG.get("log_retention_days", 14)
BASE_LOG_DIR = os.path.join("logs")


# ---------------------------------------
# 공통 로그 핸들러 생성 함수
# ---------------------------------------

def setup_logger(name: str, log_dir: str):
    Path(log_dir).mkdir(parents=True, exist_ok=True)
    log_file = os.path.join(log_dir, datetime.now().strftime("%Y-%m-%d") + ".log")

    handler = TimedRotatingFileHandler(
        filename=log_file,
        when="midnight",
        interval=1,
        backupCount=RETENTION_DAYS,
        encoding="utf-8",
        utc=False
    )
    handler.suffix = "%Y-%m-%d.log"
    handler.setLevel(logging.DEBUG)
    handler.setFormatter(logging.Formatter("[%(asctime)s] %(levelname)s - %(message)s"))

    logger = logging.getLogger(name)
    logger.setLevel(logging.DEBUG)
    logger.addHandler(handler)
    logger.propagate = False

    return logger


# ---------------------------------------
# 로그 파일 자동 삭제 유틸
# ---------------------------------------

def delete_old_logs(base_dir: str, days: int):
    threshold = datetime.now() - timedelta(days=days)
    for root, dirs, files in os.walk(base_dir):
        for file in files:
            try:
                filepath = os.path.join(root, file)
                filetime = datetime.fromtimestamp(os.path.getmtime(filepath))
                if filetime < threshold:
                    os.remove(filepath)
            except Exception as e:
                print(f"[LOG CLEANUP] 삭제 실패: {file} → {e}")


# ---------------------------------------
# 로거 인스턴스 생성
# ---------------------------------------
player_logger = setup_logger("player", os.path.join(BASE_LOG_DIR, "player"))
scraper_logger = setup_logger("scraper", os.path.join(BASE_LOG_DIR, "scraper"))

# 주기적 로그 정리 실행
delete_old_logs(BASE_LOG_DIR, RETENTION_DAYS)
