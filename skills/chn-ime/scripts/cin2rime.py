#!/usr/bin/env python3
"""把 gcin／OpenVanilla 的 .cin 碼表轉成 Rime 的 dict.yaml + schema.yaml。

用法：
    python3 cin2rime.py <input.cin> [--schema-id xiangjing] [--name 象鯨聲]
                        [--out-dir ~/.local/share/fcitx5/rime] [--dry-run]

輸出（在 out-dir 下）：
    <schema-id>.dict.yaml      碼表（text<TAB>code<TAB>weight）
    <schema-id>.schema.yaml    方案（table_translator）

設計取捨：
- .cin 的 `%keyname` 只是按鍵的顯示字，碼表用的是實體鍵字元，因此原樣保留。
- 權重依檔案順序遞減（.cin 慣例：越前面優先度越高），Rime 以 `sort: by_weight` 排序。
- 空白行、註解、欄位不足的行一律跳過；重複的 (碼, 字) 去重。
- 不修改 default.custom.yaml，只印出建議的 patch（避免覆蓋使用者既有設定）。
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

DEFAULT_OUT = Path.home() / ".local/share/fcitx5/rime"


def parse_cin(path: Path):
    """回傳 (meta, entries)。entries 為 [(text, code)]，維持檔內順序。"""
    meta = {"ename": "", "cname": "", "selkey": "1234567890", "keyname": {}}
    entries = []
    section = None
    seen = set()
    for raw in path.read_text(encoding="utf-8", errors="replace").splitlines():
        line = raw.rstrip("\n")
        stripped = line.strip()
        if not stripped:
            continue
        if stripped.startswith("%"):
            low = stripped.lower()
            if low.startswith("%keyname begin"):
                section = "keyname"
            elif low.startswith("%keyname end"):
                section = None
            elif low.startswith("%chardef begin"):
                section = "chardef"
            elif low.startswith("%chardef end"):
                section = None
            elif low.startswith("%ename"):
                meta["ename"] = stripped.split(None, 1)[1] if len(stripped.split(None, 1)) > 1 else ""
            elif low.startswith("%cname"):
                meta["cname"] = stripped.split(None, 1)[1] if len(stripped.split(None, 1)) > 1 else ""
            elif low.startswith("%selkey"):
                meta["selkey"] = stripped.split(None, 1)[1] if len(stripped.split(None, 1)) > 1 else "1234567890"
            continue
        if section == "keyname":
            parts = stripped.split(None, 1)
            if len(parts) == 2:
                meta["keyname"][parts[0]] = parts[1]
            continue
        if section != "chardef":
            continue
        parts = stripped.split()
        if len(parts) < 2:
            continue
        code, text = parts[0], parts[1]
        if not code or not text:
            continue
        if (text, code) in seen:
            continue
        seen.add((text, code))
        entries.append((text, code))
    return meta, entries


def yaml_quote(s: str) -> str:
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


def build_dict(schema_id: str, entries, name: str) -> str:
    total = len(entries)
    lines = [
        "# 由 cin2rime.py 自動產生，請勿手改（改來源 .cin 後重跑）",
        "---",
        f"name: {schema_id}",
        'version: "1.0"',
        "sort: by_weight",
        "use_preset_vocabulary: false",
        "...",
        "",
    ]
    for i, (text, code) in enumerate(entries):
        weight = total - i
        lines.append(f"{text}\t{code}\t{weight}")
    return "\n".join(lines) + "\n"


def build_schema(schema_id: str, name: str, entries, meta) -> str:
    alphabet = sorted({ch for _text, code in entries for ch in code})
    max_len = max((len(code) for _text, code in entries), default=1)
    alpha = "".join(alphabet)

    # Rime 預設會把 comma/period/minus/equal/brackets 綁成翻頁鍵。
    # 若這些字元本身就是碼字元，必須解除綁定，否則打 `z.` 會變成「下一頁」。
    # 參考 /usr/share/rime-data/key_bindings.yaml
    paging = [
        ({"-", "="}, "minus", "equal"),
        ({",", "."}, "comma", "period"),
        ({"[", "]"} , "bracketleft", "bracketright"),
    ]
    kb = []
    for chars, prev_key, next_key in paging:
        if not (chars & set(alphabet)):
            kb.append(f"    - {{ when: has_menu, accept: {prev_key}, send: Page_Up }}")
            kb.append(f"    - {{ when: has_menu, accept: {next_key}, send: Page_Down }}")
    # 與碼字元不衝突的模式切換（修飾鍵組合）
    kb.append("    - { when: always, accept: Control+Shift+1, select: .next }")
    kb.append("    - { when: always, accept: Control+Shift+2, toggle: ascii_mode }")
    key_binder_block = "key_binder:\n  bindings:\n" + "\n".join(kb) + "\n"
    disabled = [k for chars, *_ in paging for k in (chars & set(alphabet))]
    if disabled:
        note = f"# 注意：碼表用到 {' '.join(sorted(disabled))}，已停用對應的預設翻頁鍵\n"
    else:
        note = ""

    return f"""# 由 cin2rime.py 自動產生（來源：{meta.get('ename') or 'cin'}）
schema:
  schema_id: {schema_id}
  name: {yaml_quote(name)}
  version: "1.0"
  description: |
    由 .cin 碼表轉換。碼長上限 {max_len}。
    重新轉換：python3 cin2rime.py <file.cin> --schema-id {schema_id}

engine:
  processors:
    - ascii_composer
    - key_binder
    - speller
    - punctuator
    - selector
    - navigator
    - express_editor
  segmentors:
    - ascii_segmentor
    - abc_segmentor
    - punct_segmentor
    - fallback_segmentor
  translators:
    - table_translator
  filters:
    - uniquifier

speller:
  alphabet: {yaml_quote(alpha)}
  max_code_length: {max_len}
  auto_select: false

translator:
  dictionary: {schema_id}
  enable_charset_filter: false
  enable_completion: true
  enable_sentence: false
  enable_user_dict: true

punctuator:
  import_preset: default

{note}{key_binder_block}"""


def main() -> int:
    ap = argparse.ArgumentParser(description="gcin .cin → Rime dict+schema")
    ap.add_argument("cin", type=Path, help="來源 .cin 檔")
    ap.add_argument("--schema-id", default=None, help="Rime schema id（預設取檔名小寫）")
    ap.add_argument("--name", default=None, help="顯示名稱（預設 %%cname，否則 schema id）")
    ap.add_argument("--out-dir", type=Path, default=DEFAULT_OUT, help="輸出目錄")
    ap.add_argument("--dry-run", action="store_true", help="只印摘要，不寫檔")
    args = ap.parse_args()

    if not args.cin.is_file():
        print(f"找不到檔案：{args.cin}", file=sys.stderr)
        return 2

    meta, entries = parse_cin(args.cin)
    if not entries:
        print("解析不到任何 %chardef 條目，請確認檔案格式", file=sys.stderr)
        return 1

    schema_id = args.schema_id or re.sub(r"[^a-z0-9_]+", "_", args.cin.stem.lower()).strip("_")
    name = args.name or meta.get("cname") or schema_id

    codes = [c for _t, c in entries]
    print(f"來源      : {args.cin}")
    print(f"schema_id : {schema_id}")
    print(f"名稱      : {name}")
    print(f"條目      : {len(entries)}")
    print(f"碼長      : 1..{max(len(c) for c in codes)}")
    print(f"碼字元    : {''.join(sorted(set(''.join(codes))))}")
    print(f"選字鍵    : {meta.get('selkey')}")

    if args.dry_run:
        print("（dry-run：未寫檔）")
        return 0

    args.out_dir.mkdir(parents=True, exist_ok=True)
    dict_path = args.out_dir / f"{schema_id}.dict.yaml"
    schema_path = args.out_dir / f"{schema_id}.schema.yaml"
    dict_path.write_text(build_dict(schema_id, entries, name), encoding="utf-8")
    schema_path.write_text(build_schema(schema_id, name, entries, meta), encoding="utf-8")
    print(f"已寫入    : {dict_path}")
    print(f"已寫入    : {schema_path}")
    print("\n下一步：把方案加進 schema_list（例：default.custom.yaml）")
    print("patch:\n  schema_list:")
    print(f"    - schema: {schema_id}")
    print("然後重新部署：fcitx5-remote -r（或 Rime 選單 → 重新部署）")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
