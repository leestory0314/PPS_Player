# ---------------------------------------
# Module: config_manager.py
# 위치: PPS_Player/config/
# 목적: config.json 수정 및 유효성 검증
# ---------------------------------------
# Version History
# v1.4.0 - 2025.06.02 - CONFIG_PATH 상수화 및 타입 명확화
# v1.3.0 - 2025.05.29 - 절대경로, fallback 처리, 수정 시 백업
# v1.2.0 - 2025.05.26 - validate_config 추가 및 키 검사
# v1.1.0 - 2025.05.24 - 수정 및 저장 메서드 분리
# v1.0.0 - 2025.05.20 - 최초 작성
# ---------------------------------------

import json
import shutil
from typing import Dict
from PPS_Player.core.constants import CONFIG_PATH
from PPS_Player.config.settings import load_settings


class ConfigManager:
    def __init__(self):
        self.config = load_settings()

    def get(self, key: str, default=None):
        return self.config.get(key, default)

    def all(self) -> Dict:
        return self.config

    def validate_config(self, config_data: Dict) -> bool:
        required = ["store_id", "store_pw", "store_idx", "store_z_idx"]
        return all(config_data.get(k) for k in required)

    def save_config(self, new_config: Dict):
        if not self.validate_config(new_config):
            raise ValueError("⚠️ 설정 유효성 검사 실패: 필수 항목 누락")

        # 백업 후 저장
        backup_path = CONFIG_PATH.with_suffix(".bak")
        CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True)

        if CONFIG_PATH.exists():
            shutil.copy(CONFIG_PATH, backup_path)

        with open(CONFIG_PATH, "w", encoding="utf-8") as f:
            json.dump(new_config, f, ensure_ascii=False, indent=4)

        self.config = new_config
