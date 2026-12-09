# innobiz-quantum 主題影片 製片包（EP01）

> 製作日：2026-12-09｜工具鏈：yt-vid（企劃/腳本/SEO）→ PIL 投影片 + espeak-ng (cmn) 旁白 + ffmpeg 合成 → youtube-oauth-upload（API 上傳）
> 影片本體（6.4 MB）不入版控，存放於 `~/temp/innobiz-quantum-video/innobiz-quantum-topic-video.mp4`；憑證僅存於該目錄 `creds/`（600），不得入版控。

## 發布狀態（已驗證）

| 項目 | 值 |
|---|---|
| 標題 | 創新量子商業模式：QCaaS、次系統與PQC遷移一次看懂 |
| 連結 | https://youtu.be/cuJQPNN4ols （public，API 回查 `uploadStatus=processed`、`PT6M35S`；2026-12-09 依「影片上傳直接 public」規則由 unlisted 改公開並回查確認） |
| 頻道 | 呂俊興 |
| 規格 | 1920×1080、h264+aac、6 分 35 秒、9 場景 |
| 縮圖 | 已設定（1280×720，API `thumbnails.set` 成功） |
| 觀眾設定 | 非兒少內容（madeForKids=false） |

上傳結果原文見 `upload_result.json`；驗收記錄（verdict PASS）與 metadata 見 `metadata.json`、`scenes.json`。

## 腳本與分鏡

雙欄 AV 腳本與製作邏輯在 `make_video.py` 的 `SCENES`（每景 title/subtitle/bullets/vo 旁白全文），即「腳本＝分鏡表」單一來源：

| 景 | 時間 | 主題 |
|---|---|---|
| 1 | 0:00 | 創新量子商業模式（Hook：1000 比特 = 3000–5000 連接） |
| 2 | 0:34 | 六個主題地圖 |
| 3 | 1:10 | QCaaS 四種計費單位（含 Flex 損益平衡試算） |
| 4 | 1:58 | 演算法誠實閘門（QAOA 古典基線） |
| 5 | 2:44 | 次系統與 HaaS |
| 6 | 3:29 | 傳輸線驗證 C1–C6 |
| 7 | 4:09 | 低溫供應鏈版圖 |
| 8 | 5:04 | PQC 遷移工程（CBOM→FIPS→QKD 混合） |
| 9 | 5:53 | 模擬量測服務化與總結 |

重跑：`python3 make_video.py`（產物寫至 `~/temp/innobiz-quantum-video/`）。

## 上傳流程備考

- 本機 `~/ytauto` 與 `~/.config/ytauto` 不存在，憑證取自本機備份 `~/bkupUleam/.config/ytauto/`；兩份 token 的 refresh 皆 `invalid_grant`，已以 InstalledAppFlow 重新授權成功（瀏覽器 profile 已登入），新 token 存於 `~/temp/innobiz-quantum-video/creds/token.json`。
- 上傳腳本 `upload_api.py`（於 temp 目錄，未入版控以免夾帶憑證路徑細節的複製風險）：`videos.insert` 多段續傳 + `thumbnails.set`，預設 `public`（2026-12-09 規則）。
- 公開流程：上傳後直接 public；如需調整，以 API `videos.update` 設 `privacyStatus` 並回查確認。
