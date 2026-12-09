"""同源資料層:只讀 ../references 的蒸餾檔;缺檔或讀取失敗時回報 errors,不編造內容。"""

import re
from pathlib import Path

TOPICS_DIR = Path(__file__).resolve().parents[2] / "references"


def _title(text: str, fallback: str) -> str:
    m = re.search(r"^#\s+(.+)$", text, re.M)
    return m.group(1).strip() if m else fallback


def load_topics():
    topics, errors = [], []
    if not TOPICS_DIR.is_dir():
        return topics, [f"找不到參考目錄:{TOPICS_DIR}"]
    for p in sorted(TOPICS_DIR.glob("*.md")):
        try:
            text = p.read_text(encoding="utf-8")
        except OSError as exc:
            errors.append(f"{p.name}:{exc}")
            continue
        topics.append({"id": p.stem, "title": _title(text, p.stem), "path": p, "content": text})
    if not topics:
        errors.append(f"未找到任何 md 檔案於:{TOPICS_DIR}")
    return topics, errors


def search_hits(topics, query: str, limit: int = 100):
    """回傳 [(topic_title, line_no, line)];不分大小寫。"""
    q = query.strip().lower()
    if not q:
        return []
    hits = []
    for t in topics:
        for i, line in enumerate(t["content"].splitlines(), 1):
            if q in line.lower():
                hits.append((t["title"], i, line.strip()))
                if len(hits) >= limit:
                    return hits
    return hits
