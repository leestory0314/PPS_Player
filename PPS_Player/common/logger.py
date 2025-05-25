# ---------------------------------------
# Module: logger.py
# 위치: PPS_Player/common/
# 목적: player / agent 용 로거 분리 및 로그 경로 일관화
# ---------------------------------------
# Version History
# v0.3.0 - 2025.05.24 - scraper_logger, player_logger 명시 분리 및 구조 통합
# v0.2.0 - 2025.05.24 - 로거 유형 분리 및 로그 디렉토리 자동 생성
# v0.1.0 - 2025.05.22 - 기본 로거 구성
# ---------------------------------------

import logging
import os
from datetime import datetime


BASE_LOG_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', 'logs'))

os.makedirs(BASE_LOG_DIR, exist_ok=True)


def setup_logger(name: str = "default", log_dir: str = None, level=logging.INFO) -> logging.Logger:
    """
    지정된 이름과 로그 디렉토리로 logger 객체 생성
    """
    date_str = datetime.now().strftime("%Y-%m-%d")
    log_folder = os.path.abspath(log_dir or BASE_LOG_DIR)
    os.makedirs(log_folder, exist_ok=True)
    log_path = os.path.join(log_folder, f"{date_str}.log")

    logger = logging.getLogger(name)
    logger.setLevel(level)

    if not logger.handlers:
        file_handler = logging.FileHandler(log_path, encoding="utf-8")
        formatter = logging.Formatter("[%(asctime)s] %(levelname)s - %(message)s")
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)

    return logger


# ✅ Player 용 로거
player_logger = setup_logger(name="player", log_dir=os.path.join(BASE_LOG_DIR, "player"))

# ✅ Scraper Agent 용 로거
scraper_logger = setup_logger(name="scraper", log_dir=os.path.join(BASE_LOG_DIR, "scraper"))
