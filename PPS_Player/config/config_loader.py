# ---------------------------------------
# Module: config_loader.py (신규 모듈)
# 위치: PPS_Player/config/
# 목적: PyInstaller 실행환경에서도 정상적인 리소스 경로 제공
# ---------------------------------------
# Version History
# v1.0.0 - 2025.05.29 - PyInstaller 대응 리소스 경로 추적 헬퍼 추가
# ---------------------------------------

import os
import sys

def get_resource_path(relative_path: str) -> str:
    """
    PyInstaller로 빌드된 실행 파일과 일반 소스 실행을 모두 지원하는 리소스 경로 로더
    """
    if hasattr(sys, '_MEIPASS'):
        base_path = sys._MEIPASS
    else:
        base_path = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base_path, relative_path)
