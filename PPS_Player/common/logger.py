# ---------------------------------------
# Module: logger.py
# 위치: PPS_Player/common/
# 목적: player와 agent 로그를 분리하여 기록하는 공통 로거
# ---------------------------------------
# Version History
# v0.3.0 - 2025.05.22 - 로그 모드(agent/player) 분리 저장 경로 지원
# v0.2.0 - 2025.05.22 - 중복 방지, 월별 디렉토리 구조
# v0.1.0 - 2025.05.15 - 기본 logger 구현
# ---------------------------------------

import logging
import os
from datetime import datetime


def setup_logger(name="PPS_Player", mode="player") -> logging.Logger:
    """
    모듈에 따라 logs/agent/, logs/pps_player/ 디렉토리에 로그를 기록하는 로거
    :param name: 로거 이름 (ex. "PPS_Player")
    :param mode: 'agent' | 'player'
    """
    logger = logging.getLogger(name)
    if logger.handlers:
        return logger  # ✅ 중복 핸들러 방지

    # 모드에 따른 로그 디렉토리 설정
    subdir = "agent" if mode == "agent" else "pps_player"
    today = datetime.now().strftime("%Y-%m-%d")
    month_folder = today[:7]  # YYYY-MM

    base_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
    log_dir = os.path.join(base_path, "logs", subdir, month_folder)
    os.makedirs(log_dir, exist_ok=True)

    # 로그 파일 경로
    log_file = os.path.join(log_dir, f"{today}.log")
    file_handler = logging.FileHandler(log_file, encoding="utf-8")

    # 포맷터 설정
    formatter = logging.Formatter("[%(asctime)s] %(levelname)s - %(message)s")
    file_handler.setFormatter(formatter)

    logger.setLevel(logging.DEBUG)
    logger.addHandler(file_handler)
    logger.propagate = False

    return logger
