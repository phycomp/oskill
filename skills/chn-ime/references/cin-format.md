# CIN 碼表格式（gcin／OpenVanilla）與轉換細節

`.cin` 是「表格輸入法」的通用純文字格式（gcin、OpenVanilla、香草輸入法都吃）。
`scripts/cin2rime.py` 只依賴下列結構，不需要 gcin。

## 檔案結構

```
%gen_inp
%ename XiangJingSheng      ← 英文方案名
%cname 象鯨聲              ← 顯示名稱（轉換器拿來當 schema name）
%selkey 1234567890         ← 選字鍵（Rime 由 selector 處理，僅供參考）
%keyname begin
' ’                        ← 實體鍵 → 顯示字（僅美觀用，碼表用左邊的字元）
a 〡
...
%keyname end
%chardef begin
z.    。．                 ← 碼 <空白> 候選字（可多字）
,hh   「
hhjj  「」《》〈〉﹝﹞『』
z.s   眩
%chardef end
```

## 轉換規則（cin2rime.py）

| 項目 | 規則 |
|---|---|
| 區塊 | 只解析 `%keyname` 與 `%chardef`；`%` 開頭的指令行跳過 |
| 欄位 | `碼 字`，以**空白**分隔（不是 TAB）；`NF<2` 的行跳過 |
| 排序 | 維持檔內順序；權重 = `總筆數 − 序號`（越前面越優先） |
| 去重 | 相同 `(字, 碼)` 只留第一次 |
| 最長碼 | `speller.max_code_length` = 實際最長碼長 |
| alphabet | 由所有碼的字元集合自動產生 |
| 選字鍵 | `.cin` 的 `%selkey` 不直接對應 Rime；Rime 用數字鍵選候選 |

## 常見坑

1. **編碼**：gcin 舊檔可能是 Big5。`file` 顯示 `ISO-8859`／`Non-ISO extended-ASCII` 就要先 `iconv -f big5 -t utf-8`。UTF-8 檔可直接轉。
2. **碼字元與 Rime 預設鍵衝突**：`, . - = [ ]` 在 Rime 預設是翻頁鍵（`/usr/share/rime-data/key_bindings.yaml`）。轉換器會偵測 alphabet 並自動移除衝突的 `key_binder` 條目；詳見 troubleshooting T14。
3. **空白 vs TAB**：`.cin` 用空白分隔，`dict.yaml` 必須用 **TAB**；手改時別混用。
4. **重複碼**：同一碼多字很常見（`z.s` 出現兩次＝兩個候選），Rime 會依權重排序，不需要手動合併。
5. **多字條目**：`hhjj → 「」《》〈〉﹝﹞『』` 這種一次輸出多個符號的條目，Rime 會整串輸出，行為與 gcin 一致。
6. **`%keyname` 的顯示字**（如 `'` → `’`）只是給人看；實際輸入仍按實體鍵，轉換時原樣保留碼即可。

## 部署

```bash
python3 scripts/cin2rime.py ~/.gcin/XiangJingSheng.cin
# → ~/.local/share/fcitx5/rime/xiangjingsheng.{dict,schema}.yaml

# 加進 schema_list 後重啟 fcitx5（fcitx5-remote -r 不會重編）
pkill -x fcitx5; sleep 2; fcitx5 -d > ~/temp/fcitx5.log 2>&1 &
```

成功判準：`build/xiangjingsheng.{table,prism,reverse}.bin` 存在，`build/default.yaml` 的 `schema_list` 含該方案。
