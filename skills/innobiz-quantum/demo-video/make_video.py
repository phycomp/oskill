#!/usr/bin/env python3
"""innobiz-quantum 主題影片產生器：PIL 投影片 + edge-tts zh-TW-HsiaoChenNeural 旁白 + ffmpeg 合成（espeak 永久禁用）。"""
import subprocess, pathlib, json, textwrap
from PIL import Image, ImageDraw, ImageFont

OUT = pathlib.Path.home() / "temp/innobiz-quantum-video"
SCENES_DIR = OUT / "scenes"; SCENES_DIR.mkdir(parents=True, exist_ok=True)
W, H = 1920, 1080
FONT_TTC = "/usr/share/fonts/TTF/uming.ttc"
BG = (13, 17, 23); FG = (230, 237, 243); ACC = (88, 166, 255); SUB = (139, 148, 158); CARD = (22, 27, 34)

def font(size):
    return ImageFont.truetype(FONT_TTC, size, index=0)

def wrap(draw, text, fnt, max_w):
    lines, cur = [], ""
    for ch in text:
        if draw.textlength(cur + ch, font=fnt) <= max_w:
            cur += ch
        else:
            lines.append(cur); cur = ch
    if cur: lines.append(cur)
    return lines

SCENES = [
 dict(title="創新量子商業模式", subtitle="賣瓶頸，不賣整機",
  bullets=["1000 個量子位元 = 3000–5000 條低溫連接", "先爆掉的，是佈線、讀取與熱負載", "本片用六個主題，看懂錢怎麼收"],
  vo="量子電腦要擴大規模，第一個爆掉的不是晶片，而是佈線。每一千個量子位元，需要三千到五千條低溫連接，現有同軸電纜又大又熱。聰明的公司不賣整台量子電腦，專門賣這些瓶頸。本片用六個主題，帶你看懂量子、演算法與物理，到底怎麼變成一門生意。"),
 dict(title="六個主題地圖", subtitle="innobiz-quantum 蒸餾總覽",
  bullets=["01 QCaaS 與演算法", "02 次系統與 HaaS", "03 傳輸線產學驗證", "04 低溫供應鏈", "05 PQC 遷移與 QKD", "06 模擬量測服務化"],
  vo="先看地圖。第一，量子軟體與演算法怎麼收費。第二，次系統廠商不做整機、做關鍵模組。第三，低溫傳輸線如何用驗證把樣品變產品。第四，低溫基礎設施的供應鏈版圖。第五，後量子密碼的遷移工程。第六，物理模擬與量測如何服務化。我們一個一個拆解。"),
 dict(title="QCaaS：四種計費單位", subtitle="先選計費單位，再談費率",
  bullets=["每 shot：Braket $0.30/task + 每 shot 費", "每分鐘：IBM $96 起，Flex $72、Premium $48", "整機時段：每小時 $2,500–7,000", "月訂閱：Azure 大型方案每月 $125K 起", "關鍵試算：年用量 >300 QPU 分鐘，才買 Flex"],
  vo="量子雲端有四種計費單位：按次、按分鐘、整機保留時段、月訂閱。以 IBM 為例，隨用隨付每分鐘九十六美元；預買 Flex 每分鐘七十二美元，但一年至少四百分鐘。算一下，四百乘七十二，等於隨用付費三百分鐘的錢。所以年用量不超過三百個 QPU 分鐘，就不用買預付款方案。混合演算法裡，古典電腦反覆迭代的成本，常常比量子呼叫還大，千萬別漏算。"),
 dict(title="演算法的誠實閘門", subtitle="QAOA 先過古典基線",
  bullets=["QAOA 無通用 scaling advantage 定案（PRL 證據）", "先在模擬器跑，與古典求解器同題對照", "記錄 shots、深度與解的品質 gap", "無基線對照，就不宣稱加速比"],
  vo="演算法服務最怕先講加速比。本地素材引用的物理評論快報研究顯示，固定深度的 QAOA 在隨機問題上存在可達性不足，截至目前沒有通用優勢定案。今年的綜述也指出，多數研究根本沒有古典基線。所以正確的收費方式是：先建模、再和古典求解器同題對照、如實記錄每一次執行的成本與品質。客戶買的是驗證工程，不是口號。"),
 dict(title="次系統與 HaaS", subtitle="量子電腦的台積電",
  bullets=["Q-Flex 柔性超導互連 → Cryo-ASIC → Q-Readout", "硬體：ASIC $50K–200K（簡報宣稱值）", "訂閱租賃：$8K–25K/月，按比特計費", "驗證服務：$5K–15K/天，客製設計專案制", "不做整機，成為整機廠的夥伴"],
  vo="第二個主題，次系統。商業計劃書把自己定位成量子電腦的台積電：不做整機，專做最難的低溫控制工程。產品分三層，底層是柔性超導互連，中間是低溫 CMOS 讀取晶片，上層是完整讀取系統，還能用訂閱制出租。要注意，簡報裡的價格與營收數字是募資目標，不是實際業績。引用市場數字時，必須註明這是廠商宣稱。"),
 dict(title="傳輸線驗證：C1 到 C6", subtitle="樣品要變產品，先過查核點",
  bullets=["C1 規格 → C2 設計 → C3 樣品", "C4 電性量測（S 參數）→ C5 熱負載量測", "C6 SOP 定稿 + 第三方試量測 + 結案", "8 通道、4–12 GHz 柔性傳輸線", "驗收綁文件與日期，不綁工時"],
  vo="第三個主題，傳輸線驗證。計劃書用六個查核點推進：規格、設計、樣品、電性量測、熱負載量測，最後寫出標準作業程序。產品是八通道、四到十二吉赫的柔性傳輸線。重點不是線本身，而是量測程序文件化，再找第三方量測單位背書。背書和驗收文件，會變成銷售時最有力的資產。"),
 dict(title="低溫供應鏈版圖", subtitle="保固冷卻功率，才是真規格",
  bullets=["稀釋制冷寡頭格局，市占口徑須註明來源", "XLD1000sl 保固：>30 µW@20 mK、>1000 µW@100 mK", "ADR/cADR 切利基：無液氦、快速降溫", "風險：鈮、氦-3 供應；機會：台灣 FPC 轉型"],
  vo="第四個主題，低溫供應鏈。稀釋制冷機市場由兩大廠主導，但市占數字口徑不一，引用時一定要標來源。真正的規格不是最低溫度，而是保固冷卻功率。旗艦機型在二十毫開爾文有超過三十微瓦、一百毫開爾文超過一千微瓦的保固值。絕熱去磁路線從無液氦與快速降溫切入，不過連續運轉的實績還有限。而鈮和氦-3 的供應風險，決定了誰能穩定交貨。台灣的軟板廠轉型柔性互連，正好接住這個機會。"),
 dict(title="PQC 遷移工程", subtitle="QKD 是利基，PQC 是通用工程",
  bullets=["CBOM 密碼盤點 → 風險排序 → 上線", "先存後解風險：金鑰交換優先（FIPS 203）", "簽章：FIPS 204 / 205，其後排程", "QKD+ PQC 混合：proxy 接入、應用零改動"],
  vo="第五個主題，量子安全。這是最容易收費、也最晚不能拖的工程：後量子密碼遷移。做法是先盤點所有使用脆弱演算法的資產，再按先存後解的風險排序，金鑰交換優先，簽章次之。量子金鑰分發則是利基市場，用在高價值的點對點鏈路。2026 年的實證顯示，兩者混合最可行：金鑰交付走標準介面、兩路材料再組合，應用程式完全不用改。"),
 dict(title="模擬量測服務化", subtitle="閉環資料，才是護城河",
  bullets=["Q-Sim 模擬 → Q-Design 設計 → Q-Test 量測", "模擬器在 2028 年仍是常態收入線", "量測環境稀缺，按天收費", "護城河：量測資產 + 背書 + 工作流嵌入", "你的下一步：留言你想看哪個主題深挖"],
  vo="最後是模擬與量測服務化。把物理模擬、設計開發、低溫量測串成閉環，每一段都能單獨收費：模擬訂閱、量測按天、設計按專案。調查顯示，模擬器在二零二八年仍是主要架構元件，不只是過渡產品。真正的護城河不是單一工具，而是設計值與實測值比對累積下來的資料，以及工作流的嵌入。好，今天的六個主題就到這裡，想看哪一個主題的深度拆解，留言告訴我。"),
]

def render_slide(idx, sc):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 10], fill=ACC)
    d.text((90, 70), f"{idx+1:02d} / {len(SCENES):02d}", font=font(34), fill=SUB)
    d.text((90, 130), sc["title"], font=font(84), fill=FG)
    d.text((90, 240), sc["subtitle"], font=font(44), fill=ACC)
    y = 370
    for b in sc["bullets"]:
        for j, line in enumerate(wrap(d, b, font(46), W - 260)):
            if j == 0:
                d.ellipse([95, y + 14, 115, y + 34], fill=ACC)
                d.text((140, y), line, font=font(46), fill=FG)
            else:
                d.text((140, y), line, font=font(46), fill=FG)
            y += 62
        y += 18
    d.text((90, H - 80), "innobiz-quantum｜創新量子・演算法・物理商業模式", font=font(30), fill=SUB)
    p = SCENES_DIR / f"scene{idx+1:02d}.png"
    img.save(p)
    return p

VOICE = "zh-TW-HsiaoChenNeural"  # 先前分佈影片的人聲（edge-tts）；espeak 旁白永久禁用（2026-12-09 規則）

def tts(text, wav):
    subprocess.run([str(OUT / ".venv/bin/edge-tts"), "--voice", VOICE,
                    "--text", text, "--write-media", str(wav)], check=True)

def duration(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                          "-of", "csv=p=0", str(path)], capture_output=True, text=True, check=True)
    return float(out.stdout.strip())

def main():
    segs, meta = [], []
    for i, sc in enumerate(SCENES):
        png = render_slide(i, sc)
        wav = SCENES_DIR / f"scene{i+1:02d}.mp3"
        tts(sc["vo"], wav)
        dur = duration(wav) + 0.8
        seg = SCENES_DIR / f"seg{i+1:02d}.mp4"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-loop", "1", "-i", str(png), "-i", str(wav),
                        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-tune", "stillimage",
                        "-c:a", "aac", "-shortest", "-t", f"{dur:.2f}", str(seg)], check=True)
        segs.append(seg)
        meta.append({"scene": i + 1, "title": sc["title"], "duration_s": round(dur, 2), "vo_chars": len(sc["vo"])})
        print(meta[-1])
    concat = SCENES_DIR / "concat.txt"
    concat.write_text("".join(f"file '{s}'\n" for s in segs), encoding="utf-8")
    final = OUT / "innobiz-quantum-topic-video.mp4"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(concat),
                    "-c", "copy", str(final)], check=True)
    # 縮圖 1280x720
    thumb = Image.new("RGB", (1280, 720), BG)
    d = ImageDraw.Draw(thumb)
    d.rectangle([0, 0, 1280, 8], fill=ACC)
    d.text((70, 120), "量子怎麼賺錢？", font=font(110), fill=FG)
    d.text((70, 270), "QCaaS・次系統・PQC遷移", font=font(62), fill=ACC)
    d.text((70, 380), "六個主題一次看懂\n創新量子商業模式", font=font(54), fill=FG)
    d.text((70, 610), "innobiz-quantum EP01", font=font(36), fill=SUB)
    thumb_path = OUT / "thumbnail.png"; thumb.save(thumb_path)
    total = duration(final)
    (OUT / "scenes.json").write_text(json.dumps({"meta": meta, "total_s": round(total, 1)}, ensure_ascii=False, indent=2), encoding="utf-8")
    print("FINAL", final, "duration", total)

if __name__ == "__main__":
    main()
