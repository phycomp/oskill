import pathlib, re, sys
B=pathlib.Path("/home/josh/oskill/skills")
fails=[]
ep=(B/"envprof-evolve/SKILL.md").read_text()
if "profile/portable.md`（SSOT）並 push" not in ep: fails.append("envprof 未沉澱同步鐵律")
if "鐵律 5" not in (B/"env-profile-ops/SKILL.md").read_text(): fails.append("env-profile-ops 未加指標")
gen=pathlib.Path.home().joinpath(".config/opencode/environment-profile.md").read_text()
port=pathlib.Path.home().joinpath("env-profile/profile/portable.md").read_text()
m=re.search(r"## 可攜個人慣例.*?\n(.*?)\n## 本機環境快照", gen, re.S)
def lines(s): return {l.strip() for l in s.splitlines() if l.strip() and not l.startswith("#")}
if m and lines(m.group(1))!=lines(port): fails.append("生成檔內嵌慣例與 portable.md 有漂移")
for f in fails: print("RED:",f)
print("GREEN" if not fails else "")
sys.exit(1 if fails else 0)
