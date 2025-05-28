# ---------------------------------------
# Module: settings.py
# 위치: PPS_Player/config/
# 목적: config.json 로드 전용 유틸 (로거 의존 없음)
# ---------------------------------------
# Version History
# v0.1.0 - 2025.05.26 - config.json 위치 고정 및 순수 로더 구현
# ---------------------------------------

import os
import json

CONFIG_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'data', 'config.json'))


def load_settings() -> dict:
    """
    config.json 파일을 읽어 dict 형태로 반환
    """
    if not os.path.exists(CONFIG_PATH):
        raise FileNotFoundError(f"❌ config.json 파일이 없습니다: {CONFIG_PATH}")

    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        return json.load(f)
