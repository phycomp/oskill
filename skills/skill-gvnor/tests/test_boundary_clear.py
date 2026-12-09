import pathlib, sys
B=pathlib.Path("/home/josh/oskill/skills")
fails=[]
fam=(B/"skill-family/SKILL.md").read_text()
body="\n".join(fam.splitlines()[84:])  # routing/sync 區
if "→ this skill (single source of truth)" in fam: fails.append("family 仍宣稱同步 SSOT 擁有權")
if "### Repo Sync Rule" in fam: fails.append("family 仍留 Repo Sync Rule 章（應改指 push-router）")
gv=(B/"skill-gvnor/SKILL.md").read_text()
route=gv.split("## 1. Goal")[1].split("完整路由語意")[0]
for old in ["`writing-skills`","`skill-crud`","`chain-skill`"]:
    if old in route: fails.append(f"gvnor 路由表仍 hook {old}")
ws=[p.name for p in (B/"writing-skills").iterdir()]
if ws!=["SKILL.md"]: fails.append(f"writing-skills 目錄殘留: {ws}")
for f in fails: print("RED:",f)
print("GREEN" if not fails else "")
sys.exit(1 if fails else 0)
