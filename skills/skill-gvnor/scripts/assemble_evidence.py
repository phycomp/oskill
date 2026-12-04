#!/usr/bin/env python3
"""組裝統一證據包（evidence bundle）。

Stdlib-only。不執行任何 shell 指令、不修改任何技能檔。
只收集 ~/skill-reports 既有 report/manifest 的路徑與 sha256，輸出 Markdown 骨架。
"""

from __future__ import annotations

import argparse
import hashlib
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

REPORTS = Path.home() / "skill-reports"
MANIFESTS = REPORTS / "manifests"
EVIDENCE = REPORTS / "evidence"


def newest_report(skill: str) -> Path | None:
    candidates = [p for p in REPORTS.glob(f"{skill}*.md") if "evidence" not in p.parts]
    return max(candidates, key=lambda p: p.stat().st_mtime) if candidates else None


def find_manifest(skill: str) -> Path | None:
    candidates = [p for p in MANIFESTS.glob(f"{skill}*.sha256")]
    return max(candidates, key=lambda p: p.stat().st_mtime) if candidates else None


def manifest_value(path: Path | None) -> str:
    if path is None:
        return "(缺少 manifest — 不可宣稱已稽核)"
    try:
        first = path.read_text(encoding="utf-8").splitlines()[0].strip()
        return first or path.name
    except OSError:
        return path.name


def safe(text: str | None) -> str:
    if not text:
        return "(未提供)"
    return re.sub(r"\s+", " ", text).strip()


def build(skill: str, consent: str | None, scope: str | None) -> str:
    now = datetime.now(timezone.utc).astimezone()
    stamp = now.strftime("%Y%m%d-%H%M%S")
    report = newest_report(skill)
    manifest = find_manifest(skill)
    report_path = str(report) if report else "(找不到 report — 先跑 audit_skill.py)"
    manifest_path = (
        str(manifest) if manifest else "(找不到 manifest — 先跑 audit_skill.py)"
    )

    lines = [
        f"# Evidence Bundle — {skill} — {stamp}",
        "",
        "> 本檔由 skill-gvnor/scripts/assemble_evidence.py 組裝。",
        "> 只引用既有證據的路徑與值；RED/GREEN diff、claim→evidence 請由呼叫者補上並貼路徑。",
        "",
        "## 1. Intent & Scope",
        "(貼上使用者原話逐字，不改寫)",
        "",
        "## 2. Selection",
        "- 命中動詞/名詞/症狀：(逐字)",
        "- 命中的 description：(技能名 — description 逐字片段)",
        "- 為何選它：(一句話)",
        "- 不選其它技能的理由：(一句話)",
        "",
        "## 3. Audit",
        f"- Report: {report_path}",
        "- Verdict: (從 report 填入 APPROVE/CAUTION/REJECT)",
        "- Risk: (從 report 填入)",
        f"- Manifest: {manifest_path}",
        f"- sha256: {manifest_value(manifest)}",
        "- Scan stdout: (從 report 貼上)",
        "- Findings 逐行判定：(每筆列 file:line 與降級理由)",
        "",
        "## 4. Revised",
        f"- Gate 0 Consent: {safe(consent)}",
        f"- 授權範圍: {safe(scope)}",
        "- RED baseline（無技能，逐字）：(貼上)",
        "- GREEN diff: (貼上精確 diff 或路徑)",
        "- Cleanup: (列出清掉的 bytecode/cache)",
        "- Gate 5 `--verify` 結果: (DRIFT DETECTED 預期；變更清單)",
        "",
        "## 5. Lifecycle",
        "- logs/YYYY-MM-DD-<slug>.md：(路徑)",
        "- references/log-index.md：(行號)",
        "- CHANGELOG.md：(行號)",
        "",
        "## 6. Consent Records",
        f"- 授權證據: {safe(consent)}",
        f"- 授權範圍: {safe(scope)}",
        f"- 產出時間: {now.isoformat()}",
        "",
        "## 7. Verification（claim → evidence）",
        "| Claim | Evidence | 結果 |",
        "|---|---|---|",
        f"| 已做 pre-audit | {report_path} | (填 PASS/FAIL) |",
        f"| 有改前 manifest | {manifest_path} | (填 PASS/FAIL) |",
        "| 已改 R/U 為 hook | (貼 SKILL.md 行號) | (填 PASS/FAIL) |",
        "| 索引未動 | (貼 grep 輸出) | (填 PASS/FAIL) |",
        "",
    ]
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="組裝 skill-gvnor 統一證據包")
    parser.add_argument("--skill", required=True, help="技能名稱，例如 skill-crud")
    parser.add_argument("--consent", help="Gate 0 explicit consent 證據")
    parser.add_argument("--scope", help="授權範圍")
    args = parser.parse_args()

    EVIDENCE.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).astimezone().strftime("%Y%m%d-%H%M%S")
    out = EVIDENCE / f"{args.skill}-{stamp}.md"
    out.write_text(build(args.skill, args.consent, args.scope), encoding="utf-8")
    print(f"Evidence bundle: {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
