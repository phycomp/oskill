---
name: rmbkgrnd-windows
description: >
  Use when 要清掉 Windows 11 的背景常駐程式、開機自動啟動項、吃掉記憶體的常駐服務，
  或反過來要還原這些變更：使用者說「背景程式太多」「開機一堆東西自己跳出來」「記憶體快滿了」
  「LINE/Teams/Chrome/Avast 開機自己啟動」「永久移除、下次不要再啟動」，或要盤點
  Run/RunOnce、啟動資料夾、登入觸發排程、自動服務、WebView2 宿主。
  也適用於從 WSL2 用 powershell.exe 操作 Windows 主機時，輸出變成亂碼／表格爆版／
  HKLM 存取被拒／Task Manager 啟用狀態讀反的情況。
  委派：純記憶體調校（pagefile、WSL 上限）不在本技能，先做本技能再另議。
version: "1.1.0"
---

# rmbkgrnd-windows — 可還原的 Windows 11 背景程式整理

> 起源：2026-12-07 在 Windows 11 Pro（7.8GB RAM，可用僅 0.5GB）實作。實際只移除 7 個開機啟動值、
> 3 個更新服務改手動、2 個資料庫服務改手動、3 個登入觸發排程停用，可用記憶體回到 1.3GB。
> 全程備份在桌面 `win-bg-backup`，可一鍵還原。

## 核心原則

**只切斷「自動啟動」，不刪程式、不刪檔、不解除安裝；每一筆變更都能還原，且每次寫入後都讀回確認。**

「清背景程式」不是 debloat。使用者的痛點是開機後被自動拉起來的常駐程式，不是全市場的遙測服務。
把範圍放大到 SysMain／WSearch／Spooler／Xbox／Google 更新器，換來的記憶體很少，壞掉的功能很多。

## 何時用／不用

**用**
- 使用者點名某些程式開機自己啟動（LINE、Teams、Chrome、Avast、Adobe、輸入法、廠商工具）。
- 可用記憶體低，且 `vmmem`（WSL2）不是主因或使用者已接受。
- 要盤點「到底有哪些東西會在登入時跑起來」。
- 要還原先前的整理，或驗證某次整理有沒有真的生效。
- 從 WSL2 呼叫 `powershell.exe` 遇到亂碼、表格爆版、`Access is denied`。

**不用**
- 要調整 pagefile、`.wslconfig` 記憶體上限、關閉 Memory Compression → 屬記憶體調校，另案處理
  （且代理本身常跑在 `vmmem` 裡，改上限可能殺掉自己的 session）。
- 要完整移除／解除安裝程式 → 走解除安裝流程，不是本技能。
- 企業政策託管的機器（`HKLM\SOFTWARE\Policies` 已有值）→ 先確認不是 IT 推的設定。

## 五條硬規則

1. **點名範圍優先。** 只處理使用者點名的程式，加上它們在 Run／啟動資料夾／登入觸發排程／自動服務裡的條目。
   使用者說「順便清一清」也一樣：先列出「這次不動但可另議」的清單，不擅自擴大。
2. **先備份，後變更。** 動任何 Run 值之前先 `reg export` 三個機碼；改服務前先記 `StartMode`；停排程前先匯出 XML。
3. **每次寫入後讀回。** Windows 11 有些登錄值被系統保護，寫入會丟 `Attempted to perform an unauthorized operation`，
   或靜默失敗。沒讀回就回報成功＝回報假象。
4. **降級不刪除。** 服務只降到 `Manual`（不 `Disabled`、不 `sc delete`）；排程只 `Disable`（不刪）；
   Run 值可以移除（已備份），但**絕不靠改名停用**。
5. **不能動的清單寫死在流程裡。** 防毒、Smart Card 讀卡核心、音效／觸控板驅動、Wi-Fi、Windows Update、
   Store／WebView2、BitLocker/TPM 一律不碰。使用者要求也不做，除非他明確接受「功能會壞」。

### 合理化對照表

| 聽起來合理的說法 | 現實 |
|---|---|
| 「改名成 `DISABLED_xxx` 就等於停用」 | Run 機碼底下**每個值都會被執行**，改名只改了名字，程式照樣啟動。要嘛刪值（已備份），要嘛改 `StartupApproved`。 |
| 「這台記憶體太少，順手關掉 SysMain／WSearch／Spooler／遙測」 | 與「開機自動啟動」無關，收益小、功能壞得多。先做點名的項目，量完再說。 |
| 「StartupApproved 的 `02` 是啟用、`03` 是停用」 | 相反。`03` 開頭＝啟用，`02`／`04`＝停用。用 `03` 那筆去對照「它現在真的在跑」驗證一次，不要憑記憶。 |
| 「`Set-ItemProperty -Force` 設好了」 | `TaskbarDa`、`AllowNewsAndInterests` 這類值有系統級保護，會回 unauthorized operation。必須讀回，失敗就改用設定 UI。 |
| 「使用者說不用問，所以可以大改」 | 「不用問」授權的是可逆的自啟動變更，不是不可逆的解除安裝或關防毒。 |
| 「Format-Table 看起來很清楚」 | 經 WSL 傳回來會變 UTF-16＋NUL＋CR，表格的長路徑會一字一行直排。報告一律寫 UTF-8 檔。 |

## 流程

### A. 盤點（唯讀）

跑 `scripts/audit.ps1`，一次抓齊：Run/RunOnce（HKCU／HKLM／WOW6432Node）、StartupApproved、
兩個啟動資料夾、登入／開機觸發的非微軟排程、非 Windows 路徑的自動服務、記憶體前 25 名、
WebView2 的宿主是誰、防毒產品，以及 `HKLM\SOFTWARE\Policies` 的政策清單。

**先看 POLICIES 段**：若出現 `Explorer`／`WindowsUpdate`／`System`／`Google\Chrome` 這類有意義的子機碼，
代表這台可能受 IT 或安裝程式政策託管。此時停手回報，不要跟政策對打（改了也會被覆寫）。

```bash
A=$(wslpath -w ~/oskill/skills/rmbkgrnd-windows/scripts/audit.ps1)
O=$(wslpath -w /home/sam/temp/bg-audit.txt)
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "$A" -Out "$O"
tr -d '\0\r' < /home/sam/temp/bg-audit.txt | less
```

要一眼看出「誰在吃記憶體」，先分三類再下判斷：

| 類別 | 怎麼認 | 能不能動 |
|---|---|---|
| 使用者程式 | LINE、Teams、Chrome、Adobe、廠商工具 | 可（點名才動） |
| 業務安控 | 自然人憑證 HiCOS、勞保局 NEC、聯徵 JCIC、健保讀卡 | 只停 UI 自啟，**讀卡核心不動** |
| 系統／驅動 | Defender、音效、觸控板、Wi-Fi、WSL | 不動 |

`vmmem` 很大不代表要關——那是 WSL2，代理自己可能就住在裡面。先確認使用者在不在乎，再談 `.wslconfig`。

### B. 分類與提案

把盤點結果按上表分類，輸出三欄：**這次會動 / 這次不動 / 需要你裁決**。
「需要你裁決」至少涵蓋：解除安裝、關防毒、動業務安控核心、動更新服務、動 WSL 上限。

### C. 備份（與變更同一支腳本，順序在變更之前）

`scripts/trim.ps1` 每次執行都會先做：

- `reg export` 三個 Run 機碼 → `*.reg`
- 每個目標服務的原 `StartMode`／`State` → `services-before-<stamp>.json`
- 每個目標排程 → `<task>.xml`
- 之後所有動作寫入 `trim-<stamp>.log`

預設是 **dry-run**：只備份、只印計畫。先看計畫，再決定要不要 `-Apply`。

### D. 套用

先 dry-run，再一次 `-Apply`。HKCU 的部分不需要管理員；HKLM／服務／排程需要，用一次 UAC 集中處理。

```bash
T=$(wslpath -w ~/oskill/skills/rmbkgrnd-windows/scripts/trim.ps1)

# 1) dry-run：先看它打算做什麼（也會先備份）
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "$T" \
  -StartupNames 'LINE','Teams','GoogleChromeAutoLaunch_xxx','AvastBrowserAutoLaunch_xxx' \
  -Services 'GoogleUpdaterService159.0.8140.0' \
  -Tasks '\RTKCPL' \
  -Processes 'LINE','ms-teams'

# 2) 確認無誤後套用（會跳一次 UAC）
powershell.exe -NoProfile -Command "Start-Process powershell.exe -Verb RunAs -Wait -ArgumentList '-NoProfile','-ExecutionPolicy','Bypass','-File','<同上參數>'"
```

參數可用逗號或空白分隔（`-File` 模式會把 `A,B` 當成一個字串，腳本內部已拆開）。

`-Processes` 只放「現在沒在用、關掉也不痛」的程序。使用者正在打字的 Chrome、正在通話的 Teams 不要殺；
只移 Run 值同樣能達成「下次開機不要自己起來」。

若提權那一步用 UNC 路徑（`\\wsl.localhost\...`）的 `-File` 失敗（部分 PowerShell 版本不支援提權後從 UNC 讀腳本），
先把 `.ps1` 複製到 Windows 本機再跑：

```bash
cp ~/oskill/skills/rmbkgrnd-windows/scripts/trim.ps1 /mnt/c/Users/user/AppData/Local/Temp/trim.ps1
powershell.exe -NoProfile -Command "Start-Process powershell.exe -Verb RunAs -Wait -ArgumentList '-NoProfile','-ExecutionPolicy','Bypass','-File','C:\Users\user\AppData\Local\Temp\trim.ps1','-Apply',... "
```

### E. 驗證

三件事都要做，缺一不算完成：

1. **讀回**：`trim-*.log` 裡每筆都要是 `(verified)`。出現 `STILL PRESENT` 就是被保護或被拒。
2. **重跑盤點**：`Win32_StartupCommand` 不該再出現剛才移掉的項目。
3. **記憶體前後**：記下 `FreeGB` 前後值。若幾乎沒變，代表真正的兇手不是啟動項，回報事實、不要編故事。

### F. 交還原卡

複製 `scripts/restore.ps1` 到桌面（或原地用），並在回覆裡寫清楚：
改了哪幾個值、備份在哪、怎麼還原、哪幾個 App 內建的「開機啟動」要在 App 裡關。

### G. 回報「永久」的邊界

使用者說「永久移除、下次不要再啟動」時，能給的保證只有一句：**已移除的那幾筆自啟，下次登入不會再被 Run 機碼拉起來**。要同時講清楚做不到的部分：

- App 內建的「開機啟動」開關沒關 → 下次手動開該 App，它會把 Run 值寫回來。這是唯一真正「永久」的解法，且只能由使用者在 App 裡關。
- 程式更新／修復安裝／重新安裝 → 可能重建 Run 值、排程、服務啟動類型。
- 排程被重新啟用、服務被改回 Auto → 同樣是更新器的行為。

「永久」不等於「解除安裝」。若使用者要的是程式從機器消失，那是解除安裝流程（不可逆），要另外取得明確同意。

## 從 WSL2 驅動 Windows 的七個實測坑

1. **輸出編碼**：`powershell.exe` 的 stdout 經 WSL 會帶 NUL 與 CR，`file` 甚至判成 binary。
   一律把報告寫成檔案（`Set-Content -Encoding UTF8`），讀回時 `tr -d '\0\r'`。
2. **表格爆版**：`Format-Table` 遇到長路徑會把 `PathName` 直排成一行一個字。用 `"{0} | {1}" -f ...` 或 `ConvertTo-Csv`。
3. **提權**：WSL 呼叫的 `powershell.exe` 沒有管理員權限，`HKLM`／服務會 `Access is denied`／`Requested registry access is not allowed`。
   用 `Start-Process -Verb RunAs -Wait`（會跳 UAC，無法代按），且**提權視窗的 stdout 拿不到**，必須寫 log 檔。
4. **被保護的登錄值**：同一機碼下 `__probe` 可寫、`TaskbarDa` 不可寫，代表是**值級**保護，不是機碼 ACL。
   這種情況下不要重試、不要改 ACL，直接回報「此值受系統保護」，改走設定 UI。
5. **Appx StartupTask 的 State 別猜**：新版 Teams 這類 MSIX 的自啟存在 AppModel 底下，
   各欄位語意隨版本變。先讀一個「確定正在自啟」的項目當基準，或直接叫使用者在 App 設定裡關。
6. **`-File` 的陣列參數**：`-StartupNames a,b` 進到腳本是單一字串 `"a,b"`。腳本要自己 `-split ','`。
7. **提權 + UNC 路徑**：腳本放在 WSL 裡時 `wslpath -w` 給的是 `\\wsl.localhost\...`。多數情況可用，
   但有些 PowerShell 版本在 `-Verb RunAs` 後無法從 UNC 讀 `-File`，且工作目錄是 `C:\Windows\System32`。
   失敗就把 `.ps1` 複製到 `C:\Users\<user>\AppData\Local\Temp\` 再跑。

## 需求 → 正確做法

| 需求 | 做法 | 不要做 |
|---|---|---|
| 使用者程式不要開機啟動 | 刪除對應 Run 值（先 `reg export`）＋在 App 內關閉自啟 | 改名成 `DISABLED_*`、改 `StartupApproved` 的 byte 陣列 |
| 啟動資料夾的捷徑 | 刪除 `.lnk`（先記下目標）或讓使用者在工作管理員停用 | 改副檔名後留在同一資料夾（還在，只是不執行，容易誤會） |
| 更新器不要常駐 | 服務改 `Manual`（需要時會自己被叫起來） | `Disabled`／刪除服務 |
| 廠商排程（音效／電源） | `Disable-ScheduledTask`＋匯出 XML | 刪除排程 |
| 現在就吃掉記憶體 | 停父程序（連帶收掉它的 WebView2 子程序） | 只殺 `msedgewebview2` 子程序，父程序會再開回來 |
| Widgets 面板 | 設定 → 個人化 → 工作列關閉（或移除 WebExperience Appx） | 硬寫 `TaskbarDa`／`AllowNewsAndInterests`（會被拒） |
| 「永久移除，下次不要再啟動」 | 移除 Run 值＋叫使用者關 App 內建自啟，並說清楚更新後可能回來（見流程 G） | 宣稱「永久」、順手解除安裝 |
| 現在正開著的 Chrome／Teams | 只移 Run 值，不殺程序（下次開機自然不起來） | 當場殺掉使用者正在用的視窗 |

## 絕對不動

- **安全**：`WinDefend`、`MsMpEng`、`WdNisSvc`、`SecurityHealthService`、`mpssvc`、Tamper Protection。
- **讀卡／憑證核心**：`SCardSvr`、HiCOS／HiPKI／NEC／JCIC 的讀卡驅動與服務。只可停它們的托盤 UI 自啟。
- **驅動**：顯示、音效（`AudioSrv`、`RtkAudioService`、Dolby DAX）、觸控板（`SynTPEnhService`）、`WlanSvc`、藍牙（有裝置時）。
- **系統存續**：`RpcSs`、`DcomLaunch`、`Power`、`PlugPlay`、`EventLog`、`ProfSvc`、`CryptSvc`、`Winmgmt`、`BFE`、`Dhcp`、`Dnscache`、`LanmanWorkstation`。
- **更新／商店**：`wuauserv`、`UsoSvc`、`BITS`、`AppXSvc`、`ClipSVC`、`StateRepository`。
- **資料面**：`WinSxS`、pagefile、Memory Compression、WebView2 runtime（一堆 App 依賴）。

## 常見錯誤

1. 改名停用 Run 值 → 程式照樣啟動。
2. 沒讀回就說「已停用」→ 被保護的值其實沒寫進去。
3. 把「清背景程式」做成 debloat → 關掉十幾個系統服務，記憶體只省幾十 MB。
4. 直接停業務安控（自然人憑證、勞保局、聯徵）→ 使用者報稅／投保當天壞掉。
5. 只用 `Get-Process` 找大戶，漏掉「父程序已死、WebView2 子程序還在」的殭屍樹。
6. 忘記 App 內建的「開機啟動」開關 → 下次開 App 又把 Run 值加回來。
7. 把提權腳本的 stdout 當結果 → 提權視窗的輸出根本沒回到 WSL。

## 腳本

| 檔案 | 用途 |
|---|---|
| `scripts/audit.ps1` | 唯讀盤點，輸出 UTF-8 報告（含 WebView2 宿主、記憶體分組） |
| `scripts/trim.ps1` | 備份＋變更；預設 dry-run，`-Apply` 才寫入；每筆變更都讀回 |
| `scripts/restore.ps1` | 從備份還原 Run／服務／排程；預設 dry-run，`-Apply` 才寫入 |

實例與數字見 `references/case-2026-12-07.md`。

## Version Log

- **v1.1.0（2026-12-07）**：GREEN 兩組（「不用問直接清」與「永久移除＋自然人憑證」）都照技能執行後補的洞：
  盤點加 `HKLM\SOFTWARE\Policies` 前置判斷（政策託管就停手）、新增流程 G 說明「永久」的真實邊界、
  `-Processes` 不得殺使用者正在用的程式、提權遇 UNC 路徑的 fallback、`-File` 陣列參數坑列為第 7 條。
- **v1.0.0（2026-12-07）**：初版。來源是同日在本機的實作（7 個 Run 值、3 個更新服務、2 個資料庫服務、3 個排程），
  加上兩個 RED baseline 的失敗：改名停用無效、StartupApproved 判讀相反、被保護的值靜默失敗、debloat 越界、
  WSL 輸出亂碼。把「先備份、每次讀回、只降級不刪除」寫成硬規則。
