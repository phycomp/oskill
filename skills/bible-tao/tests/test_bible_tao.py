import pathlib, sys
view = pathlib.Path("/home/josh/三目錄/14_宗教與修行/聖經證道_檢視展示/src/views/bible_sermon.py").read_text()
code = "\n".join(l for l in view.splitlines() if not l.strip().startswith("#"))
skill = pathlib.Path("/home/josh/oskill/skills/bible-tao/SKILL.md")
fails=[]
if ".metric(" in code: fails.append("展示頁仍有 metric")
if 'st.subheader("檔案盤點")' in code: fails.append("展示頁仍有檔案盤點")
if not skill.exists(): fails.append("bible-tao SKILL.md 不存在")
elif "不出現檔案盤點" not in skill.read_text() or "不出現 metric" not in skill.read_text():
    fails.append("bible-tao 未沉澱新規則")
for f in fails: print("FAIL:", f)
print("GREEN: bible-tao 規則與展示頁一致" if not fails else "RED")
sys.exit(1 if fails else 0)
