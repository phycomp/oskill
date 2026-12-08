---
name: nvim-rc
version: 1.0.0
description: >
  在 Linux 維護 Neovim 設定（~/.config/nvim/init.vim）啟動健康：
  棄用 API 警告（vim.tbl_flatten）、python3 provider 遺失（E319）、
  py3file 兄弟模組 import 失敗、遠端外掛未註冊、模組名稱碰撞等症狀的判因與修復。
  Use when Neovim startup shows deprecation warnings, E319 python3 provider
  errors, ModuleNotFoundError from py3file scripts, or remote plugins not
  registering in the manifest.
  Triggers: nvim 啟動警告、vim.tbl_flatten is deprecated、E319、python3 provider、
  checkhealth vim.deprecated、py3file import 失敗、UpdateRemotePlugins、
  遠端外掛未註冊、nvim-rc.
allowed-tools: Read Write Bash
---

# Nvim-Rc — Neovim 啟動健康修復

把「nvim 啟動跳警告／一堆 E319」變成可判因的流程。適用本機架構：`init.vim`（vimscript 入口）→ `lua/` 自訂模組（`rtp+=~/.config/nvim/lua`）→ paq 外掛（`~/.local/share/nvim/site/pack/paqs/start/`）→ python host（`py/` 的 py3file 腳本 + `rplugin/python3/` 遠端外掛）。**先分層定位，再動手**：警告可能來自外掛而非你的設定檔、E319 可能是環境變數而非套件缺失。

## 核心不變式

1. **警告的來源要先分清**：`init.vim`／`lua/` 無呼叫 ≠ 沒有問題——pack 外掛在 vimrc 之後載入，其呼叫的棄用 API 警告會出現在啟動訊息裡。
2. **provider 壞掉時，所有 python 錯誤都被遮住**。先修 provider（E319），被遮住的 `ModuleNotFoundError` 等真錯誤會這時才現形，逐一處理即可。
3. **`let $PYTHONPATH` 必須在第一次 python 呼叫之前設定**（provider 子行程在首次呼叫時才 spawn，繼承當時的環境）；放錯位置等於沒設。
4. **遠端外掛的 traceback 被截斷**（pynvim host 用 `format_exc(5)`）。不要在截斷的訊息上猜測——用獨立 python 重現 import 看完整錯誤與實際載入的檔案路徑。
5. **模組名碰撞優先懷疑同名檔**：`py/` 進入 PYTHONPATH 後，host 的 `import slide` 會優先找到 `py/slide.py` 而非 `rplugin/python3/slide.py`（host 用 `sys.path.append`，PYTHONPATH 排在前面）。這類問題改名無引用的那支檔案即可，不要改 host。

## 1. 診斷（先擷取證據，不要先改）

```bash
nvim --version | head -3
mkdir -p ~/temp
# headless 擷取啟動訊息（暫存一律 ~/temp）
timeout 90 nvim --headless "+redir! > /home/josh/temp/nvim-msgs.txt" \
  "+silent messages" "+redir END" +qa 2>~/temp/nvim-stderr.txt
grep -c "E319" ~/temp/nvim-msgs.txt
grep -ci "deprecat" ~/temp/nvim-msgs.txt ~/temp/nvim-stderr.txt

# 警告是誰呼叫的？分開 grep「自己的設定」與「外掛」
grep -rn "tbl_flatten" ~/.config/nvim/ 2>/dev/null | head
grep -rln "tbl_flatten" ~/.local/share/nvim/site/pack/*/start/ \
  --include="*.lua" --include="*.vim" 2>/dev/null

# python 環境現況
echo "VIRTUAL_ENV=${VIRTUAL_ENV:-<unset>}"
python3 -c "import pynvim; print(pynvim.__version__)"
```

## 2. 症狀對照表

### T1 `vim.tbl_flatten is deprecated`（Nvim ≥0.11 外掛呼叫舊 API）

**判因**：自己的 `init.vim`／`lua/` 沒有呼叫（先 grep 確認）；是 pack 外掛在載入時呼叫已棄用的 `vim.tbl_flatten`（實例：chadtree、coq_nvim legacy、nvim-snippy、nvim-autopairs；plenary 已改用 `vim.iter` 不觸發）。
**修法**：在 `init.vim` 最上方（lua require 與外掛載入之前）放墊片，以舊版「一層攤平」語意重新實作，不必逐一改外掛原始碼（改了會被外掛更新覆蓋），也不必批次更新外掛：

```vim
lua << EOF
if vim.tbl_flatten then
  vim.tbl_flatten = function(t)
    local flattened = {}
    for _, v in ipairs(t) do
      if type(v) == 'table' then
        for _, v2 in ipairs(v) do
          table.insert(flattened, v2)
        end
      else
        table.insert(flattened, v)
      end
    end
    return flattened
  end
end
EOF
```

**驗證**：`nvim --headless "+redir! > ~/temp/x.txt" +"lua print(vim.inspect(vim.tbl_flatten({{1,2},{3},4})))" +"redir END" +qa` 應得 `{ 1, 2, 3, 4 }`，且啟動訊息無 deprecated 字樣。外掛日後更新後墊片無害，可保留。

### T2 `E319: No "python3" provider found`（每個 py3file 都報錯）

**判因**：`g:python3_host_prog` 被設定成不存在的路徑。常見寫法 `getenv('VIRTUAL_ENV').'/bin/python'` 在未啟用 venv 時得到 `/bin/python`。
**修法**：僅在 `VIRTUAL_ENV` 有效（含 executable 檢查）時才設定，否則交由 nvim 自動偵測：

```vim
let s:venv_dir = getenv('VIRTUAL_ENV')
if s:venv_dir !=# v:null && s:venv_dir !=# '' && executable(s:venv_dir . '/bin/python')
  let g:python3_host_prog = s:venv_dir . '/bin/python'
endif
```

再確認系統 python 有 `pynvim`（`python3 -c "import pynvim"`）。Arch 可用 pacman 的 `python-neovim`（安裝 `python-pynvim`+`python-greenlet`），或依全域規則用 `uv pip install --system --break-system-packages pynvim`。同時檢查你的 py 腳本依賴的套件（如 bs4、PIL、pptx）在目標解釋器存在與否——系統沒有就用 uv 裝到使用者網站套件目錄，不要假設 venv 一定存在。原本「在 venv 內開 nvim」的流程由上面的條件式保留，不受影響。

### T3 py3file 兄弟模組 `ModuleNotFoundError`（同目錄明明有該檔）

**判因**：Neovim 的 python host **不會**把 py3file 所在目錄加入 `sys.path`。同目錄多個檔案互 import（常見於自訂 `py/` 目錄）必然失敗。
**修法**：在第一個 `py3file` 之前把目錄放進 `PYTHONPATH`（字串拼接要處理原本為空的情況）：

```vim
let $PYTHONPATH = expand('~/.config/nvim/py') . (empty($PYTHONPATH) ? '' : ':' . $PYTHONPATH)
```

provider 子行程在首次 python 呼叫時 spawn 並繼承環境，因此這行必須在所有 py3file 之前、且在任何可能觸發 python 的 lua 載入之後要特別注意順序（放 vimrc 夠前的位置最保險）。
**驗證**：把該行暫時註解時錯誤重現、取消註解時消失，即證明是此路徑根因。

### T4 遠端外掛未註冊（UpdateRemotePlugins 後 manifest 沒有它）

**判因流程**（traceback 被 host 截成 5 幀，不要靠它猜）：
1. 先看該外掛是否**根本不在註冊清單**，再獨立重現：`PYTHONPATH=<py目錄> python3 -c "import sys; sys.path.append('<rplugin目錄>'); import <模組名>; print(__file__)"`——印出的路徑若不是你預期的那支，就是**模組名碰撞**（T5）；若直接報錯，依錯誤處理依賴缺失／模組缺檔。
2. **缺檔**：到備份來源找（本機在 `~/bkupUleam`：先 `find` 鬆散檔，再用 python `tarfile` 掃各封存檔成員名——注意大檔跳過原則與 zip 的 cp437 檔名還原）。找到後放回原對應目錄；注意封存內的同名檔可能是**符號連結**指向別的路徑，要追到真正檔案那份封存。
3. **外掛本身的 import 期錯誤**：讀其訊息檔的 `NameError loading plugin at ...` 段落，結合獨立重現定位。遠端外掛在模組層不可使用裸 `vim`（host 掃描期不存在全域 `vim`）；方法內若要用編輯器 API 一律走注入的 `self.nvim`。

**修法後**：重新執行 `UpdateRemotePlugins`，確認 manifest 出現該外掛（`grep -c <名> ~/.local/share/nvim/rplugin.vim`）；在 venv 內啟動過 nvim 後，建議在該環境再跑一次以該 host 重新生成 manifest。

### T5 模組名碰撞（`py/slide.py` 蓋掉 `rplugin/python3/slide.py`）

**判因**：PYTHONPATH 在前的情況下，host 的 `import slide` 先命中 `py/` 的同名檔。`py/` 那支（py3file 式、用裸 `vim`）在 host 脈絡必然 `NameError`，症狀就是 T4 的「莫名其妙的載入失敗」。
**修法**：先 `grep` 確認該 py 檔在 `init.vim`／`lua/`／其他 py 檔**無任何引用**，再改名（如 `slidePyFile.py`）消除碰撞；不要用符號連結留舊名（連結檔仍會被當成同名模組命中）。改名後以 T4 的獨立重現確認 `__file__` 指向遠端外掛那支。

### T6 單一 py3file 壞檔中斷整個啟動

**修法**：對已知缺依賴的單檔用 `try/catch` 包覆並留一行提示，模組補回即自動恢復，不要整段註解掉（註解後難發現，更難知道何時該恢復）：

```vim
try
  py3file ~/.config/nvim/py/文麥簡.py
catch
  echom '文麥簡.py 未載入（依賴載入失敗，見上方錯誤）'
endtry
```

## 3. 驗證門檻

| 檢查 | 合格標準 |
|---|---|
| headless 啟動 | `messages` 與 `stderr` 皆 0 bytes，或只剩預期的一行提示；exit 0 |
| 錯誤計數 | E319 = 0、E5108 = 0、deprecat = 0 |
| 墊片單測 | `tbl_flatten({{1,2},{3},4})` = `{1,2,3,4}` |
| provider | `python3 -c "import pynvim"` 在目標解釋器成功 |
| 遠端外掛 | manifest 含預期外掛名；其依賴模組在 host 外可獨立 import |

## 4. 日常維護

- 新增 py3file 兄弟模組：直接放進已在 PYTHONPATH 的 `py/` 即可；新增遠端外掛後記得跑 `:UpdateRemotePlugins`。
- 外掛批次更新（paq 等）後若墊片不再被需要：保留無害，但可順手確認啟動警告是否已由外掛自身消除。
- 在 venv 內外切換啟動 nvim 後，遠端外掛 manifest 建議以當次 host 重新生成。
- 任何診斷暫存輸出都寫 `~/temp/`（全域鐵律），不要用系統暫存目錄。

## 邊界

- 不批次更新全部外掛（paq 的 `:PaqUpdate` 副作用大，非必要不做）；只在單一外掛本身為根因且有把握時更新該支。
- 不改外掛原始碼（更新即被覆蓋）；設定檔層的墊片／條件式是長久解。
- 改名任何設定檔前先 grep 確認無引用；自己腳本的邏輯除非明確要求，不要順手改。
- Python 套件安裝一律依全域規則用 uv（見 `~/.config/opencode/AGENTS.md` 鐵律 2），系統套件管理（pacman）僅限官方 repo 既有套件。

## Logic check

- 每個症狀都有可觀測判據（grep 命中、headless 訊息計數、獨立 import 的 `__file__`），不靠猜測。
- 修法順序即診斷順序：先 provider（T2）再現形錯誤（T3/T6），模組問題（T4/T5）最後處理——順序反了會被遮蔽訊號誤導。
- 不 hook 其他技能；與 `chn-ime` 無耦合（僅在 Python 套件安裝一節引用全域規則）。
