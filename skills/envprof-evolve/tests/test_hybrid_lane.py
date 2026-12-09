import pathlib, sys
B=pathlib.Path("/home/josh/oskill/skills")
fails=[]
er=(B/"evolv-router/SKILL.md").read_text()
if len(er.splitlines())>=40: fails.append("evolv-router 未降 thin alias")
ep=(B/"envprof-evolve/SKILL.md").read_text()
for kw in ["進化泳道入口","evolv-skill","darwin-skill","E0"]:
    if kw not in ep: fails.append(f"envprof 缺泳道內容: {kw}")
gv=(B/"skill-gvnor/SKILL.md").read_text()
if "泳道" not in gv: fails.append("gvnor 路由列未標泳道")
for f in fails: print("RED:",f)
print("GREEN" if not fails else "")
sys.exit(1 if fails else 0)
