# ---------------------------------------
# Module: parser.py
# 위치: PPS_Player/core/scraper/
# 목적: HTML → 테이블 상태 데이터로 파싱 처리
# ---------------------------------------
# Version History
# v1.1.0 - 2025.06.23 - 의존성 제거 및 단독 유닛테스트 가능 구조로 재정리
# v1.0.0 - 2025.06.14 - 최초 상태 파싱 구조 구현
# ---------------------------------------

from bs4 import BeautifulSoup
from datetime import datetime


class StatusParser:
    def parse(self, html: str) -> list:
        """
        Ajax HTML로부터 테이블 상태 목록 추출
        """
        soup = BeautifulSoup(html, "html.parser")
        rows = soup.select("div.tr-fx-nw.tr-fxstr.tr-fx-c")
        parsed = []

        for box in rows:
            try:
                table_name_tag = box.select_one("div.f-40.bold")
                user_info_spans = box.select("div.bw-lg-6 span")

                remain_time_tag = None
                time_blocks = box.select("div.bw-lg-3.tr-fxc.bw-aln-c div")
                for div in time_blocks:
                    text = div.get_text(strip=True)
                    if "분" in text:
                        remain_time_tag = div
                        break

                if not (table_name_tag and remain_time_tag and len(user_info_spans) >= 6):
                    continue

                now_year = datetime.now().year
                parsed.append({
                    "table_name": table_name_tag.text.strip(),
                    "user_name": user_info_spans[1].text.strip(),
                    "start_time": datetime.strptime(f"{now_year}.{user_info_spans[3].text.strip()}", "%Y.%m.%d %H:%M").strftime("%Y-%m-%d %H:%M:%S"),
                    "end_time": datetime.strptime(f"{now_year}.{user_info_spans[5].text.strip()}", "%Y.%m.%d %H:%M").strftime("%Y-%m-%d %H:%M:%S"),
                    "remaining_time": int(''.join(filter(str.isdigit, remain_time_tag.text.strip()))),
                    "status": "playing"
                })
            except Exception:
                continue

        return parsed

