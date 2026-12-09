#!/usr/bin/env python3
"""evolve.py - 技能進化閉環協調器（S0-S6 的可執行骨架）。

把 evolv-router 的閉環落成可稽核指令：
  S0 定錨   init         建立 run、快照 parent、鎖定案例集（sha256）
  S2 假設   hypothesize  寫入單一假設（一輪一個，不可覆寫）
  S3 驗證   score        用 track1 確定性 checker 算 U（parent / child 各一次）
  S4 裁決   decide       ΔU + holdout + 棘輪規則 → keep / revert，寫 results.tsv
  S6 證據   report       產生 evidence bundle；apply 需 keep + audit APPROVE + --yes

不變量（違反即拒絕執行）：
- 一輪只改單一假設。
- holdout 負值一律 revert（即使 dev 提升）。
- 沒有 audit report 含 APPROVE 不得套用到真實技能目錄。
- U / ΔU 只由確定性 checker 計算；LLM judge 只出診斷標籤。
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent          # .../skillevolve-sg/evolve
SG = ROOT.parent                               # .../skillevolve-sg
sys.path.insert(0, str(SG / "track1"))

import checker  # noqa: E402  (track1/checker.py)

RUNS = Path(os.environ.get("EVOLVE_RUNS", ROOT / "runs"))
LEDGER = Path(os.environ.get("EVOLVE_LEDGER", ROOT / "results.tsv"))
TRACE = Path(os.environ.get("EVOLVE_TRACE", ROOT / "trace.jsonl"))

LEDGER_HEADER = "round_id\tskill\tparent_U\tchild_U\tdelta_U\tverdict\treason\tts\n"


# ---------------------------------------------------------------- helpers

def _now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _fail(msg: str) -> None:
    raise SystemExit(f"error: {msg}")


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _manifest(root: Path) -> dict[str, str]:
    return {
        str(p.relative_to(root)): _sha256_file(p)
        for p in sorted(root.rglob("*")) if p.is_file()
    }


def _manifest_size(root: Path) -> int:
    return sum(p.stat().st_size for p in root.rglob("*") if p.is_file())


def _run_dir(name: str) -> Path:
    run = RUNS / name
    if not (run / "spec.json").exists():
        _fail(f"run 不存在: {run}（先 init）")
    return run


def _load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _save(path: Path, payload: dict) -> None:
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def _layer_u(details: list[dict], prefix: str) -> float | None:
    rows = [r for r in details if str(r["layer"]).startswith(prefix)]
    if not rows:
        return None
    return round(sum(int(r["pass"]) for r in rows) / len(rows), 6)


# ---------------------------------------------------------------- commands

def cmd_init(args: argparse.Namespace) -> None:
    run = RUNS / args.name
    if run.exists():
        _fail(f"{run} 已存在；換名字或先刪除")
    skill = Path(args.skill).expanduser().resolve()
    cases = Path(args.cases).expanduser().resolve()
    if not (skill / "SKILL.md").is_file():
        _fail(f"{skill} 不是技能目錄（缺 SKILL.md）")
    checker.load_cases(cases)  # 先驗證案例集格式

    (run / "parent").mkdir(parents=True)
    (run / "child").mkdir()
    (run / "responses").mkdir()
    shutil.copytree(skill, run / "parent" / "snapshot")

    manifest = _manifest(run / "parent" / "snapshot")
    (run / "parent" / "manifest.sha256").write_text(
        "".join(f"{h}  {rel}\n" for rel, h in manifest.items()), encoding="utf-8"
    )

    spec = {
        "round_id": args.name,
        "skill": str(skill),
        "skill_name": skill.name,
        "cases": {"path": str(cases), "sha256": _sha256_file(cases)},
        "parent_manifest_sha256": hashlib.sha256(
            json.dumps(manifest, sort_keys=True).encode()
        ).hexdigest(),
        "hypothesis": None,
        "created_at": _now(),
        "status": "open",
    }
    _save(run / "spec.json", spec)
    print(f"S0 完成: {run}\n  parent 快照 {len(manifest)} 檔，案例集 {spec['cases']['sha256'][:12]}…")


def cmd_hypothesize(args: argparse.Namespace) -> None:
    run = _run_dir(args.run)
    spec = _load(run / "spec.json")
    if spec.get("hypothesis"):
        _fail("本輪已有假設；一輪一假設，請開新 run")
    spec["hypothesis"] = {"text": args.text, "created_at": _now()}
    _save(run / "spec.json", spec)
    print(f"S2 假設已鎖定: {args.text}")


def cmd_score(args: argparse.Namespace) -> None:
    run = _run_dir(args.run)
    spec = _load(run / "spec.json")
    if args.arm not in ("parent", "child"):
        _fail("--arm 只能是 parent 或 child")
    cases = checker.load_cases(spec["cases"]["path"])
    responses_path = Path(args.responses).expanduser().resolve()
    responses = checker.load_responses(responses_path)
    result = checker.score_batch(cases, responses)

    scores_path = run / "scores.json"
    scores = _load(scores_path) if scores_path.exists() else {}
    if args.arm in scores:
        _fail(f"{args.arm} 已評分；一次 run 每臂只算一次（要重算請開新 run）")
    scores[args.arm] = {
        "U": result["U"],
        "responses_sha256": _sha256_file(responses_path),
        "scored_at": _now(),
        "detail": result,
    }
    _save(scores_path, scores)
    shutil.copy2(responses_path, run / "responses" / f"{args.arm}{responses_path.suffix}")
    print(f"{args.arm} U={result['U']:.3f} ({result['passed']}/{result['total']})")


def cmd_decide(args: argparse.Namespace) -> None:
    run = _run_dir(args.run)
    spec = _load(run / "spec.json")
    if not spec.get("hypothesis"):
        _fail("S2 未定：先用 hypothesize 寫入單一假設")
    if (run / "tally.json").exists():
        _fail("本 run 已裁決；一次 run 只裁決一次")
    scores_path = run / "scores.json"
    if not scores_path.exists():
        _fail("尚無評分（先 score parent 與 child）")
    scores = _load(scores_path)
    for arm in ("parent", "child"):
        if arm not in scores:
            _fail(f"缺 {arm} 臂評分")

    parent_u, child_u = scores["parent"]["U"], scores["child"]["U"]
    du = round(child_u - parent_u, 6)

    holdout_parent = _layer_u(scores["parent"]["detail"]["details"], "holdout")
    holdout_child = _layer_u(scores["child"]["detail"]["details"], "holdout")

    if holdout_parent is not None and holdout_child is not None and holdout_child < holdout_parent:
        verdict, reason = "revert", f"holdout 負值 ({holdout_parent}→{holdout_child})"
    elif du > 0:
        verdict, reason = "keep", "ΔU>0"
    elif du == 0:
        parent_size = _manifest_size(run / "parent" / "snapshot")
        child = run / "child"
        child_size = _manifest_size(child) if any(child.rglob("*")) else None
        if child_size is not None and child_size < parent_size:
            verdict, reason = "keep", "ΔU=0 且 child 較短"
        else:
            verdict, reason = "revert", "ΔU=0 且無體積增益"
    else:
        verdict, reason = "revert", "ΔU<0"

    tally = {
        "round_id": spec["round_id"],
        "parent_U": parent_u,
        "child_U": child_u,
        "delta_U": du,
        "holdout": {"parent": holdout_parent, "child": holdout_child},
        "verdict": verdict,
        "reason": reason,
        "decided_at": _now(),
    }
    _save(run / "tally.json", tally)

    spec["status"] = f"decided:{verdict}"
    _save(run / "spec.json", spec)

    LEDGER.parent.mkdir(parents=True, exist_ok=True)
    if not LEDGER.exists():
        LEDGER.write_text(LEDGER_HEADER, encoding="utf-8")
    with LEDGER.open("a", encoding="utf-8") as fh:
        fh.write(
            f"{spec['round_id']}\t{spec['skill_name']}\t{parent_u:.6f}\t{child_u:.6f}\t"
            f"{du:+.6f}\t{verdict}\t{reason}\t{_now()}\n"
        )
    with TRACE.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps({
            "ts": _now(),
            "round_id": spec["round_id"],
            "skill": spec["skill_name"],
            "hypothesis": spec["hypothesis"]["text"],
            "delta_U": du,
            "verdict": verdict,
            "gain": None,  # 無 E2 盲評 + E3 實跑，不宣稱進化增益
        }, ensure_ascii=False) + "\n")

    print(f"S4 裁決: {verdict}（ΔU={du:+.3f}；{reason}）")


def cmd_report(args: argparse.Namespace) -> None:
    run = _run_dir(args.run)
    spec = _load(run / "spec.json")
    tally_path = run / "tally.json"
    if not tally_path.exists():
        _fail("尚未裁決（先 decide）")
    tally = _load(tally_path)
    scores = _load(run / "scores.json")

    lines = [
        f"# Evidence bundle · {spec['round_id']}",
        "",
        f"- 技能：`{spec['skill_name']}`（{spec['skill']}）",
        f"- 假設：{spec['hypothesis']['text']}",
        f"- 案例集：`{spec['cases']['path']}` sha256={spec['cases']['sha256'][:16]}…",
        f"- U：parent {tally['parent_U']:.6f} → child {tally['child_U']:.6f}"
        f"（ΔU {tally['delta_U']:+.6f}）",
        f"- holdout：{tally['holdout']}",
        f"- 判定：**{tally['verdict']}**（{tally['reason']}）",
        f"- 裁決時間：{tally['decided_at']}",
        "",
        "| case | layer | parent | child |",
        "|---|---|---|---|",
    ]
    parent_rows = {r["case_id"]: r for r in scores["parent"]["detail"]["details"]}
    child_rows = {r["case_id"]: r for r in scores["child"]["detail"]["details"]}
    for case_id in sorted(parent_rows):
        p = "pass" if parent_rows[case_id]["pass"] else "FAIL"
        c_raw = child_rows.get(case_id)
        c = "missing" if c_raw is None else ("pass" if c_raw["pass"] else "FAIL")
        lines.append(f"| {case_id} | {parent_rows[case_id]['layer']} | {p} | {c} |")
    lines += [
        "",
        "> 限制：U 為確定性字面斷言的相對比較，不是絕對能力分數；",
        "> 未經 E2 盲評 + E3 實跑不得宣稱進化增益。",
        "",
    ]
    bundle = "\n".join(lines)
    out = run / "evidence-bundle.md"
    out.write_text(bundle, encoding="utf-8")
    print(f"S6 evidence bundle: {out}")
    if args.publish:
        dest = Path(os.environ.get("EVOLVE_PROPOSALS", Path.home() / "skill-reports" / "proposals"))
        dest.mkdir(parents=True, exist_ok=True)
        target = dest / f"{spec['round_id']}.md"
        target.write_text(bundle, encoding="utf-8")
        print(f"已發布 proposal: {target}")


def cmd_apply(args: argparse.Namespace) -> None:
    run = _run_dir(args.run)
    spec = _load(run / "spec.json")
    tally_path = run / "tally.json"
    if not tally_path.exists():
        _fail("尚未裁決（先 decide）")
    tally = _load(tally_path)
    if tally["verdict"] != "keep":
        _fail(f"verdict={tally['verdict']}，只有 keep 可以套用")

    audit = Path(args.audit_report).expanduser()
    if not audit.is_file():
        _fail(f"audit report 不存在: {audit}")
    if "APPROVE" not in audit.read_text(encoding="utf-8", errors="replace"):
        _fail("audit report 未含 APPROVE")

    child = run / "child"
    if not any(child.rglob("*")):
        _fail("child 快照為空（先把候選技能檔放進 child/）")

    skill = Path(spec["skill"])
    if not args.yes:
        print(f"[dry-run] 將以 {child} 取代 {skill}（先備份到 run 目錄）；加 --yes 執行")
        return

    backup = run / f"backup-parent-{datetime.now().strftime('%Y%m%d-%H%M%S')}"
    shutil.copytree(skill, backup)
    shutil.rmtree(skill)
    shutil.copytree(child, skill)
    print(f"已套用；原版備份於 {backup}")


# ---------------------------------------------------------------- CLI

def build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("init", help="S0：建立 run、快照 parent、鎖定案例集")
    p.add_argument("--name", required=True)
    p.add_argument("--skill", required=True)
    p.add_argument("--cases", required=True)
    p.set_defaults(fn=cmd_init)

    p = sub.add_parser("hypothesize", help="S2：鎖定單一假設")
    p.add_argument("--run", required=True)
    p.add_argument("--text", required=True)
    p.set_defaults(fn=cmd_hypothesize)

    p = sub.add_parser("score", help="S3：以確定性 checker 算某臂 U")
    p.add_argument("--run", required=True)
    p.add_argument("--arm", required=True, choices=["parent", "child"])
    p.add_argument("--responses", required=True)
    p.set_defaults(fn=cmd_score)

    p = sub.add_parser("decide", help="S4：ΔU + holdout + 棘輪規則")
    p.add_argument("--run", required=True)
    p.set_defaults(fn=cmd_decide)

    p = sub.add_parser("report", help="S6：產生 evidence bundle")
    p.add_argument("--run", required=True)
    p.add_argument("--publish", action="store_true", help="另存到 ~/skill-reports/proposals/")
    p.set_defaults(fn=cmd_report)

    p = sub.add_parser("apply", help="套用候選（需 keep + audit APPROVE + --yes）")
    p.add_argument("--run", required=True)
    p.add_argument("--audit-report", required=True)
    p.add_argument("--yes", action="store_true")
    p.set_defaults(fn=cmd_apply)
    return ap


def main() -> None:
    args = build_parser().parse_args()
    args.fn(args)


if __name__ == "__main__":
    main()
