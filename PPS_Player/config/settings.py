# ---------------------------------------
# Module: settings.py
# 위치: PPS_Player/config/
# 목적: config.json 로더
# ---------------------------------------
# Version History
# v1.3.0 - 2025.06.02 - constants.CONFIG_PATH 구조 정비 및 예외 대응
# v1.2.0 - 2025.05.29 - get_resource_path 적용 및 예외 처리 추가
# v1.1.0 - 2025.05.26 - 경로 상수화, 로깅 제거
# v1.0.0 - 2025.05.20 - 최초 작성
# ---------------------------------------

import json
from pathlib import Path
from PPS_Player.core.constants import CONFIG_PATH

def load_settings() -> dict:
    """
    config.json 로딩. 존재하지 않으면 빈 딕셔너리 반환
    """
    if not CONFIG_PATH.exists():
        return {}

    try:
        with open(CONFIG_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}

CONFIG = load_settings()
