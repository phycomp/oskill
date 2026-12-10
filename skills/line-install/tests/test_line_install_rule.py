import pathlib, sys
t=pathlib.Path("/home/josh/oskill/skills/line-install/SKILL.md").read_text()
fails=[]
if "com.usebottles.bottles" not in t: fails.append("缺 Bottles flatpak ID")
if "不要直接用系統 wine" not in t and "而不是直接使用 WINE" not in t: fails.append("缺 Flatpak 鐵律")
tb=pathlib.Path.home().joinpath(".icewm/toolbar").read_text()
active=[l for l in tb.splitlines() if l.startswith("prog ") and "LINE" in l]
if any(" wine " in l for l in active): fails.append(f"toolbar 仍有 wine 直跑 LINE: {active}")
if not any("com.usebottles.bottles" in l for l in active): fails.append("toolbar 無 Bottles 啟動行")
for f in fails: print("RED:",f)
print("GREEN" if not fails else "")
sys.exit(1 if fails else 0)
