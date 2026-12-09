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
    return topics, errors
