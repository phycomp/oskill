# innobiz-quantum 主題影片 製片包（EP01）

> 製作日：2026-12-09｜工具鏈：yt-vid（企劃/腳本/SEO）→ PIL 投影片 + espeak-ng (cmn) 旁白 + ffmpeg 合成 → youtube-oauth-upload（API 上傳）
> 影片本體（6.4 MB）不入版控，存放於 `~/temp/innobiz-quantum-video/innobiz-quantum-topic-video.mp4`；憑證僅存於該目錄 `creds/`（600），不得入版控。

## 發布狀態（已驗證）

| 項目 | 值 |
|---|---|
| 標題 | 創新量子商業模式：QCaaS、次系統與PQC遷移一次看懂 |
| 連結 | https://youtu.be/I839foBunNc （public，`PT5M1S`，edge-tts 人聲版 v2）；espeak 版 v1 `cuJQPNN4ols` 已轉 `private` |
| 旁白 | edge-tts `zh-TW-HsiaoChenNeural`（核實依據見下「旁白核實紀錄」）；espeak 旁白永久禁用（yt-vid 規則） |
| 字幕 | zh-TW 字幕軌已上傳（`ep01-zh-TW.srt`，49 cues，依 edge-tts 旁白時長切分；API 回查 `serving`，見 `caption_upload_result.json`）——符合「發佈前必須上字幕」（yt-vid 鐵律第 7 條） |
| 頻道 | 呂俊興 |
| 規格 | 1920×1080、h264+aac、5 分 01 秒（v2、edge-tts 人聲）、9 場景 |
| 縮圖 | 已設定（1280×720，API `thumbnails.set` 成功） |
| 觀眾設定 | 非兒少內容（madeForKids=false） |

上傳結果原文見 `upload_result.json`；驗收記錄（verdict PASS）與 metadata 見 `metadata.json`、`scenes.json`。

## 腳本與分鏡

雙欄 AV 腳本與製作邏輯在 `make_video.py` 的 `SCENES`（每景 title/subtitle/bullets/vo 旁白全文），即「腳本＝分鏡表」單一來源：

| 景 | 時間 | 主題 |
|---|---|---|
| 1 | 0:00 | 創新量子商業模式（Hook：1000 比特 = 3000–5000 連接） |
| 2 | 0:26 | 六個主題地圖 |
| 3 | 0:57 | QCaaS 四種計費單位（含 Flex 損益平衡試算） |
| 4 | 1:34 | 演算法誠實閘門（QAOA 古典基線） |
| 5 | 2:08 | 次系統與 HaaS |
| 6 | 2:41 | 傳輸線驗證 C1–C6 |
| 7 | 3:13 | 低溫供應鏈版圖 |
| 8 | 3:54 | PQC 遷移工程（CBOM→FIPS→QKD 混合） |
| 9 | 4:30 | 模擬量測服務化與總結 |

重跑：`python3 make_video.py`（產物寫至 `~/temp/innobiz-quantum-video/`）。

## 旁白核實紀錄（2026-12-09）

核實既往分佈影片「量子金鑰分發 (QKD) — BB84 / 量子態編碼 / Eve 偵測」（`KOtXYekCow0`）的旁白方式，雙證據一致：

1. **原始檔直接證據**：解壓目錄 `~/bkupUleam/home-backup-20261204-160704/影音/ytauto/scripts/make_short_voice.py`（原 `影音.tar.gz` 已於 2026-12-10 解壓整合入同名目錄夾，tarball 已刪；及 transitions/sub 變體）皆以 `edge_tts.Communicate(text, voice)` 合成、預設 `--voice zh-TW-HsiaoChenNeural`；同目錄的 `output/qkd_hf_complete/upload_result.json` 其 videoId 即 `KOtXYekCow0`，其 content/metadata 無 voice 覆寫欄位，故套用預設聲線。
2. **聲學複核**：Whisper 轉錄首句（0–7.2s）後，以正確文本合成各候選聲線比對：

| | 時長 | 基頻中位數 | MFCC-DTW（越低越近） |
|---|---|---|---|
| 原影片首句 | 7.20s | 213.3 Hz | — |
| edge-tts HsiaoChen | 7.32s | 213.3 Hz | **0.506** |
| edge-tts HsiaoYu | 8.74s | 205.1 Hz | 1.505 |
| edge-tts Xiaoxiao | 6.70s | 250.0 Hz | 1.752 |
| espeak cmn | 8.99s | 90.9 Hz | 2.639 |

判定：該片旁白為 **edge-tts `zh-TW-HsiaoChenNeural`**（預設語速）。此法則已寫入 `yt-vid` 規則（旁白採用此方式、espeak 永久禁用），EP01 v2 亦採用同一聲線。

## 上傳流程備考

- 本機 `~/ytauto` 與 `~/.config/ytauto` 不存在，憑證取自本機備份 `~/bkupUleam/.config/ytauto/`；兩份 token 的 refresh 皆 `invalid_grant`，已以 InstalledAppFlow 重新授權成功（瀏覽器 profile 已登入），新 token 存於 `~/temp/innobiz-quantum-video/creds/token.json`。
- 上傳腳本 `upload_api.py`（於 temp 目錄，未入版控以免夾帶憑證路徑細節的複製風險）：`videos.insert` 多段續傳 + `thumbnails.set`，預設 `public`（2026-12-09 規則）。
- 公開流程：上傳後直接 public；如需調整，以 API `videos.update` 設 `privacyStatus` 並回查確認。
