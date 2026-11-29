# 軌道 1 · 確定性驗收器

這個目錄只做一件事：把「U / ΔU」從感覺變成可重算的數字。

## 度量合約

- `U` = 固定、分層抽樣的 validation 案例通過率，由 `checker.py` 的純文字斷言計算。
- `ΔU` = `child_U − parent_U`，同一組 validation 案例。
- LLM judge 只出診斷標籤，**不進 U／ΔU**。
- 診斷批次與驗收批次必須不相交（§3.4）：前者挑最差單例，後者決定去留。

## 檔案格式

案例集（`cases.json`）：

```json
{
  "cases": [
    {
      "case_id": "v01",
      "layer": "diagnosis | validation",
      "prompt": "給代理的壓力情境",
      "assertions": [
        {"kind": "contains", "text": "獨立驗收"},
        {"kind": "min_hits", "patterns": ["ψ", "π", "ΔU"], "n": 2}
      ]
    }
  ]
}
```

代理回應（`responses.jsonl`）：

```json
{"case_id": "v01", "response": "代理的原始回答"}
```

## 用法

```bash
cd /home/sam/metaskill-evolve-impl
python3 track1/checker.py track1/cases.json track1/responses.jsonl
python3 -m unittest discover -s tests -v
```

缺回應的案例算 **FAIL**，不算跳過——這是為了避免「沒跑就當通過」灌高 U。

## 限制

- 斷言是字面／正則比對，能驗「有沒有說到關鍵條件」，不能驗語意正確性。
- 因此 U 只適合當**相對比較**（parent vs child），不當絕對能力分數。
- 分層是標籤層級的 pass rate，不是統計抽權；別拿它做顯著性宣稱。
