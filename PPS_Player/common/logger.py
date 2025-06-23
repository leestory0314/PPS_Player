# ---------------------------------------
# Module: logger.py
# 목적: 로급 설정 모듈 (scraper/player 등 공통 사용)
# ---------------------------------------
# Version History
# v0.4.0 - 2025.06.05 - Path 변환 및 중복 핸들러 방지 로직 추가
# v0.3.0 - 2025.06.01 - constants 기반 로그 디렉터리 경로 적용
# v0.2.0 - 2025.05.24 - 로그 분리 저장 및 삭제 정책 적용
# v0.1.0 - 2025.05.20 - 기본 로거 구성 (file handler)
# ---------------------------------------

import logging
from logging.handlers import TimedRotatingFileHandler
from pathlib import Path

from PPS_Player.config.settings import CONFIG
from PPS_Player.core.constants import LOG_PLAYER_DIR, LOG_SCRAPER_DIR


# 공통 로그 설정
LOG_RETENTION_DAYS = CONFIG.get("log_retention_days", 7)
LOG_LEVEL = CONFIG.get("log_level", "DEBUG")


def setup_logger(name: str, log_dir) -> logging.Logger:
    """
    타임 로테이션 기반 로거 생성 함수
    """
    # log_dir이 str이면 Path로 변환
    log_dir = Path(log_dir) if isinstance(log_dir, str) else log_dir
    log_dir.mkdir(parents=True, exist_ok=True)

    logger = logging.getLogger(name)
    logger.setLevel(LOG_LEVEL)
    logger.propagate = False

    # 중복 핸들러 방지
    if logger.hasHandlers():
        return logger

    log_path = log_dir / f"{name}.log"
    handler = TimedRotatingFileHandler(
        filename=str(log_path),
        when="midnight",
        interval=1,
        backupCount=LOG_RETENTION_DAYS,
        encoding="utf-8"
    )
    formatter = logging.Formatter(
        fmt="[%(asctime)s] %(levelname)s - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )
    handler.setFormatter(formatter)
    logger.addHandler(handler)

    return logger


# scraper_logger / player_logger 개별 제공
scraper_logger = setup_logger("scraper", LOG_SCRAPER_DIR)
player_logger = setup_logger("player", LOG_PLAYER_DIR)
