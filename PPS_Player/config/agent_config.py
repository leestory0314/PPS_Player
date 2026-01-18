# ---------------------------------------
# Module: agent_config.py
# 위치: PPS_Player/config/
# 목적: scraper 전용 설정 객체 정의 및 config.json 파싱
# ---------------------------------------
# Version History
# v1.0.0 - 2025.06.23 - AgentConfig 클래스로 scraper 설정 분리 적용
# ---------------------------------------

import json
import os

class AgentConfig:
    def __init__(self, data):
        self.base_url = data["url"]
        self.store_id = data["store_id"]
        self.store_pw = data["store_pw"]
        self.store_idx = data["store_idx"]
        self.store_z_idx = data["store_z_idx"]
        self.db_path = data["database"]["status"]
        self.polling_interval = data.get("polling_interval", 30)
        self.log_dir = data["log_dirs"]["scraper"]


def load_config(path="PPS_Player/config.json") -> AgentConfig:
    """
    config.json 파일을 로드하여 AgentConfig 객체 반환
    """
    if not os.path.exists(path):
        raise FileNotFoundError(f"⚠️ config.json 경로 없음: {path}")

    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
        return AgentConfig(data)
