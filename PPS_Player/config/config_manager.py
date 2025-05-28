# ---------------------------------------
# Module: config_manager.py
# 위치: PPS_Player/config/
# 목적: config.json 설정 읽기/수정/저장 기능 제공
# ---------------------------------------
# Version History
# v0.2.0 - 2025.05.26 - settings 기반 config 접근 통일
# v0.1.0 - 2025.05.24 - 설정 객체 기반 구조 구현
# ---------------------------------------

import json
from PPS_Player.config.settings import CONFIG_PATH, load_settings
from PPS_Player.common.logger import setup_logger

logger = setup_logger("config")


class ConfigManager:
    """
    config.json을 불러오고, key 수정 및 저장을 수행하는 설정 관리자
    """

    def __init__(self):
        self.path = CONFIG_PATH
        self.config = load_settings()

    def get(self, key: str, default=None):
        """
        설정 값 조회
        """
        return self.config.get(key, default)

    def set(self, key: str, value):
        """
        설정 값 수정
        """
        self.config[key] = value
        logger.debug(f"🔧 설정 변경: {key} = {value}")

    def save(self):
        """
        config.json 파일로 저장
        """
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump(self.config, f, indent=2, ensure_ascii=False)
        logger.info("✅ config.json 저장 완료")
