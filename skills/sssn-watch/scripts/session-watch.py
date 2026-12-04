#!/usr/bin/env python3
"""
OpenCode session DB 輪詢監看（唯讀）。

用途：以 watermark 偵測自上次檢查後的新 session / 新訊息，可選關鍵字過濾，輸出變更報告。
DB 一律 file:...?mode=ro 開啟；唯一寫入是 --state-file（若指定）。
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sqlite3
from pathlib import Path

DB = "/home/sam/.local/share/opencode/opencode.db"
DEFAULT_OUTDIR = "/home/sam/opencode-session-watch"
SECRET_PATTERNS = [
    re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}"),
    re.compile(r"\bgithub_pat_[A-Za-z0-9_]{20,}"),
    re.compile(r"\bsk-[A-Za-z0-9_\-]{20,}"),
    re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    re.compile(r"\bxox[baprs]-[A-Za-z0-9\-]{10,}"),
    re.compile(r"\bglpat-[A-Za-z0-9_\-]{20,}"),
    re.compile(r"\bnpm_[A-Za-z0-9]{20,}"),
    re.compile(r"\bhf_[A-Za-z0-9]{20,}"),
    re.compile(r"\bAIza[0-9A-Za-z_\-]{30,}"),
]


class QueryError(Exception):
    pass


def connect_ro():
    return sqlite3.connect(f"file:{DB}?mode=ro", uri=True)


def now_ms() -> int:
    return int(dt.datetime.now(dt.timezone.utc).timestamp() * 1000)


def ts(ms):
    if not ms:
        return ""
    try:
        return dt.datetime.fromtimestamp(ms / 1000).strftime("%Y-%m-%d %H:%M:%S")
    except Exception:
        return ""


def redact(s: str) -> str:
    s = str(s or "")
    for pat in SECRET_PATTERNS:
        s = pat.sub("[REDACTED]", s)
    return s


def one_line(s, n=180):
    s = re.sub(r"\s+", " ", str(s or "")).strip()
    return s[:n] + (" …" if len(s) > n else "")


def parse_since(s: str) -> int:
    s = (s or "24h").strip().lower()
    m = re.fullmatch(r"(\d+)([hdm])", s)
    if m:
        n = int(m.group(1))
        unit = m.group(2)
        sec = n * (3600 if unit == "h" else 86400 if unit == "d" else 60)
        return now_ms() - sec * 1000
    for fmt in ("%Y-%m-%d", "%Y-%m-%d %H:%M", "%Y-%m-%d %H:%M:%S"):
        try:
            local = dt.datetime.strptime(s, fmt)
            return int(local.timestamp() * 1000)
        except Exception:
            pass
    raise QueryError(f"無法解析 --since: {s!r}（支援 24h/7d/30m/YYYY-MM-DD）")


# ----------------------------- 簡易布林查詢 ---------------------------------
class Leaf:
    def __init__(self, raw):
        self.raw = raw
        self.needle = raw.lower()

    def match(self, text: str) -> bool:
        return self.needle in text.lower()

    def count(self, text: str) -> int:
        return text.lower().count(self.needle)


def tokenize(q):
    toks = []
    i, n = 0, len(q)
    while i < n:
        ch = q[i]
        if ch.isspace():
            i += 1
            continue
        if ch in "()":
            toks.append(ch)
            i += 1
            continue
        if ch in "'\"":
            quote = ch
            i += 1
            buf = []
            while i < n and q[i] != quote:
                buf.append(q[i])
                i += 1
            if i >= n:
                raise QueryError("未閉合引號")
            i += 1
            toks.append(("TERM", "".join(buf)))
            continue
        buf = []
        while i < n and (not q[i].isspace()) and q[i] not in "()":
            buf.append(q[i])
            i += 1
        word = "".join(buf)
        low = word.lower()
        if low in ("and", "or"):
            toks.append(low.upper())
        else:
            toks.append(("TERM", word))
    return toks


class Parser:
    def __init__(self, toks):
        self.toks = toks
        self.i = 0

    def peek(self):
        return self.toks[self.i] if self.i < len(self.toks) else None

    def eat(self, kind=None):
        t = self.peek()
        if t is None:
            return None
        if kind and t != kind:
            return None
        self.i += 1
        return t

    def parse(self):
        if not self.toks:
            return None
        node = self.parse_or()
        if self.peek() is not None:
            raise QueryError(f"多餘 token: {self.peek()!r}")
        return node

    def parse_or(self):
        node = self.parse_and()
        while self.eat("OR"):
            node = ("OR", node, self.parse_and())
        return node

    def parse_and(self):
        node = self.parse_atom()
        while True:
            t = self.peek()
            if t == "AND":
                self.eat("AND")
                node = ("AND", node, self.parse_atom())
            elif t is not None and t != "OR" and t != ")":
                node = ("AND", node, self.parse_atom())
            else:
                break
        return node

    def parse_atom(self):
        t = self.peek()
        if t == "(":
            self.eat("(")
            node = self.parse_or()
            if not self.eat(")"):
                raise QueryError("缺少 )")
            return node
        if isinstance(t, tuple) and t[0] == "TERM":
            self.eat()
            return Leaf(t[1])
        raise QueryError(f"非預期 token: {t!r}")


def parse_query(q):
    q = (q or "").strip()
    if not q:
        return None
    return Parser(tokenize(q)).parse()


def eval_node(node, text):
    if node is None:
        return True
    if isinstance(node, Leaf):
        return node.match(text)
    op, a, b = node
    if op == "AND":
        return eval_node(a, text) and eval_node(b, text)
    if op == "OR":
        return eval_node(a, text) or eval_node(b, text)
    raise QueryError(f"未知節點: {op}")


def count_node(node, text):
    if node is None:
        return 0
    if isinstance(node, Leaf):
        return node.count(text)
    op, a, b = node
    return count_node(a, text) + count_node(b, text)


# ----------------------------- 訊息抽取 ---------------------------------
def extract_text(data_obj):
    parts = []
    for part in data_obj.get("parts") or []:
        if not isinstance(part, dict):
            continue
        typ = part.get("type")
        if typ in ("text", "reasoning", "tool_result", "tool-call", "tool_call"):
            text = part.get("text") or part.get("content") or part.get("input") or part.get("output")
            if isinstance(text, (dict, list)):
                text = json.dumps(text, ensure_ascii=False)
            if text:
                parts.append(str(text))
        elif typ in ("tool", "tool-invocation"):
            for k in ("name", "input", "output", "result", "error"):
                v = part.get(k)
                if v:
                    if isinstance(v, (dict, list)):
                        v = json.dumps(v, ensure_ascii=False)
                    parts.append(str(v))
    if not parts and isinstance(data_obj.get("text"), str):
        parts.append(data_obj["text"])
    if not parts and isinstance(data_obj.get("content"), str):
        parts.append(data_obj["content"])
    return "\n".join(parts)


# ----------------------------- 主要邏輯 ---------------------------------
def load_state(path: Path):
    if not path.exists():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception as e:
        raise QueryError(f"無法讀取 state-file: {path}: {e}")


def save_state(path: Path, state: dict):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp.replace(path)


def fetch_sessions(conn, since_ms, top_only):
    q = """
    SELECT id, title, parent_id, agent, model, time_created, time_updated
    FROM session_v2
    WHERE time_updated >= ?
    """
    args = [since_ms]
    if top_only:
        q += " AND parent_id IS NULL"
    q += " ORDER BY time_updated ASC, id ASC"
    return conn.execute(q, args).fetchall()


def fetch_messages(conn, session_id, since_ms):
    return conn.execute(
        """
        SELECT id, type, seq, time_created, time_updated, data
        FROM session_message
        WHERE session_id = ? AND time_updated > ?
        ORDER BY time_updated ASC, seq ASC, id ASC
        """,
        (session_id, since_ms),
    ).fetchall()


def message_role(data_obj):
    for key in ("role", "type"):
        v = data_obj.get(key)
        if isinstance(v, str) and v:
            return v
    return ""


def run(args):
    state_path = Path(args.state_file) if args.state_file else None
    state = load_state(state_path) if state_path else None
    if state:
        watermark = int(state.get("watermark_ms") or 0)
    else:
        watermark = parse_since(args.since)

    query_node = parse_query(args.query)
    conn = connect_ro()
    try:
        sessions = fetch_sessions(conn, watermark, args.top_only)
        changes = []
        max_seen = watermark
        scanned_messages = 0
        for sid, title, parent_id, agent, model, t_created, t_updated in sessions:
            msgs = fetch_messages(conn, sid, watermark)
            for mid, mtype, seq, m_created, m_updated, data in msgs:
                scanned_messages += 1
                max_seen = max(max_seen, int(m_updated or 0), int(t_updated or 0))
                try:
                    obj = json.loads(data) if isinstance(data, str) else (data or {})
                except Exception:
                    obj = {}
                if not args.include_skills and isinstance(obj.get("skills"), list):
                    obj = dict(obj)
                    obj.pop("skills", None)
                text = extract_text(obj)
                if not text:
                    continue
                if query_node and not eval_node(query_node, text):
                    continue
                role = message_role(obj) or mtype or ""
                hit_count = count_node(query_node, text) if query_node else 1
                changes.append({
                    "session_id": sid,
                    "title": title or "",
                    "kind": "top" if not parent_id else "child",
                    "parent_id": parent_id,
                    "agent": agent or "",
                    "model": model or "",
                    "session_updated": ts(t_updated),
                    "message_id": mid,
                    "message_type": mtype,
                    "role": role,
                    "seq": seq,
                    "message_time": ts(m_updated),
                    "message_time_ms": int(m_updated or 0),
                    "hits": hit_count,
                    "snippet": redact(one_line(text, 220)),
                })
        max_seen = max(max_seen, watermark)
    finally:
        conn.close()

    changes.sort(key=lambda x: (x["message_time_ms"], x["session_id"], x["seq"]))
    limited = changes[: args.limit]
    report = {
        "snapshot": ts(now_ms()),
        "db": DB,
        "watermark_ms": watermark,
        "watermark": ts(watermark),
        "new_watermark_ms": max_seen,
        "new_watermark": ts(max_seen),
        "query": args.query or "",
        "top_only": bool(args.top_only),
        "scanned_sessions": len(sessions),
        "scanned_messages": scanned_messages,
        "changes": limited,
        "total_changes": len(changes),
        "truncated": len(changes) > len(limited),
    }

    if args.init:
        if state_path:
            save_state(state_path, {"watermark_ms": max_seen, "updated_at": report["snapshot"], "query": args.query or "", "top_only": bool(args.top_only)})
        if args.json:
            print(json.dumps({"ok": True, "initialized": True, **report}, ensure_ascii=False, indent=2))
        else:
            print(f"Initialized watermark: {report['new_watermark']} ({max_seen})")
            print(f"State file: {state_path}" if state_path else "State file: (none)")
        return 0

    if state_path:
        save_state(state_path, {"watermark_ms": max_seen, "updated_at": report["snapshot"], "query": args.query or "", "top_only": bool(args.top_only)})

    if args.outdir:
        outdir = Path(args.outdir)
        outdir.mkdir(parents=True, exist_ok=True)
        stamp = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
        md_path = outdir / f"sssn-watch-{stamp}.md"
        md_path.write_text(render_md(report), encoding="utf-8")
        report["report_path"] = str(md_path)

    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(render_md(report))
    return 0


def render_md(report):
    lines = []
    lines.append("# SSSN Watch 變更報告")
    lines.append("")
    lines.append(f"- Snapshot: {report['snapshot']}")
    lines.append(f"- DB: `{report['db']}`（唯讀）")
    lines.append(f"- Watermark: {report['watermark']} ({report['watermark_ms']}) -> {report['new_watermark']} ({report['new_watermark_ms']})")
    lines.append(f"- Query: `{report['query']}`" if report['query'] else "- Query: (none)")
    lines.append(f"- Scope: {'top-only' if report['top_only'] else 'all sessions'}")
    lines.append(f"- Scanned sessions: {report['scanned_sessions']}; scanned messages: {report['scanned_messages']}")
    lines.append(f"- Changes: {report['total_changes']}" + (" (truncated)" if report['truncated'] else ""))
    lines.append("")
    if not report["changes"]:
        lines.append("No new matching messages.")
        return "\n".join(lines) + "\n"
    lines.append("| time | kind | session | title | role | hits | snippet |")
    lines.append("|---|---|---|---|---|---:|---|")
    for c in report["changes"]:
        snippet = c["snippet"].replace("|", "\\|").replace("\n", " ")
        title = (c["title"] or "").replace("|", "\\|")
        lines.append(f"| {c['message_time']} | {c['kind']} | `{c['session_id']}` | {title} | {c['role']} | {c['hits']} | {snippet} |")
    return "\n".join(lines) + "\n"


def main():
    ap = argparse.ArgumentParser(description="OpenCode session DB watermark watch (read-only)")
    ap.add_argument("--state-file", help="watermark 狀態檔 JSON")
    ap.add_argument("--init", action="store_true", help="只建立/更新 watermark，不輸出歷史 delta")
    ap.add_argument("--since", default="24h", help="無 state 時初始時間窗，預設 24h；支援 30m/24h/7d/YYYY-MM-DD")
    ap.add_argument("--query", "-q", default="", help="可選關鍵字過濾，支援簡單 AND/OR/括號，預設相鄰 AND")
    ap.add_argument("--top-only", action="store_true", help="只看 top-level session")
    ap.add_argument("--include-skills", action="store_true", help="包含 data.skills 注入文字")
    ap.add_argument("--limit", type=int, default=50, help="最多列出變更筆數")
    ap.add_argument("--json", action="store_true", help="輸出 JSON")
    ap.add_argument("--outdir", help="另存 Markdown 報告目錄")
    args = ap.parse_args()
    try:
        raise SystemExit(run(args))
    except QueryError as e:
        print(f"ERROR: {e}")
        raise SystemExit(2)


if __name__ == "__main__":
    main()
