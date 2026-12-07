"""大學演示工具 — 同源資料讀取（唯一來源：同層 大學_蒸餾/）。

規則見 toolkit-viz SSOT A.3 / A.4：讀同一份來源，缺來源時回傳 errors 降級、
不編造內容；路徑由本檔位置相對推導，不硬編絕對路徑。
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

# src/data.py → parents[1] = 大學_演示工具；parents[2] = 讀書會。
# 蒸餾目錄與演示工具同層，因此不複製來源、不保留第二份快照。
DATA_DIR = Path(__file__).resolve().parents[2] / "大學_蒸餾"


@dataclass(frozen=True)
class Doc:
    path: Path
    label: str
    title: str


def _title_of(text: str, fallback: str) -> str:
    for line in text.splitlines():
        if line.startswith("# "):
            return line[2:].strip()
    return fallback


def _label_of(path: Path) -> str:
    prefix, _, rest = path.stem.partition("_")
    return f"{prefix} · {rest}" if rest else prefix


def load_docs(data_dir: Path | None = None) -> tuple[list[Doc], list[str]]:
    """回傳 (文件清單, 錯誤清單)；data_dir 僅供測試注入，預設走相對來源。"""
    base = Path(data_dir) if data_dir is not None else DATA_DIR
    errors: list[str] = []
    if not base.is_dir():
        return [], [f"找不到蒸餾來源目錄：{base}（預期與演示工具同層的 大學_蒸餾/）"]

    files = sorted(base.glob("*.md"))
    if not files:
        return [], [f"來源目錄沒有 md 檔：{base}"]

    docs: list[Doc] = []
    for path in files:
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeError) as exc:
            errors.append(f"讀取失敗：{path.name} — {exc}")
            continue
        docs.append(
            Doc(path=path, label=_label_of(path), title=_title_of(text, path.stem))
        )

    if not docs:
        errors.append("所有來源檔皆無法讀取，已降級為空清單。")
    return docs, errors


def read_doc(path: Path) -> str:
    """讀單一來源檔；讀不到回傳空字串，由呼叫端顯示錯誤。"""
    try:
        return Path(path).read_text(encoding="utf-8")
    except (OSError, UnicodeError):
        return ""


def split_sections(content: str) -> tuple[str, list[tuple[str, str]]]:
    """切成 (前導, [(章節標題, 內文)])；以 `## ` 為章節界線。"""
    preamble: list[str] = []
    sections: list[tuple[str, str]] = []
    current_title = ""
    current_lines: list[str] = []
    for line in content.splitlines():
        if line.startswith("## "):
            if current_title:
                sections.append((current_title, "\n".join(current_lines).strip()))
            current_title = line[3:].strip()
            current_lines = [line]
        elif current_title:
            current_lines.append(line)
        else:
            preamble.append(line)
    if current_title:
        sections.append((current_title, "\n".join(current_lines).strip()))
    return "\n".join(preamble).strip(), sections
