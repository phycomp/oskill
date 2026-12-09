import pathlib, sys
B=pathlib.Path("/home/josh/oskill/skills")
fails=[]
ep=(B/"envprof-evolve/SKILL.md").read_text()
if "/home/sam" in ep: fails.append("envprof 仍有 /home/sam 路徑")
if not (B/"darwin-skill/scripts/darwin.py").exists(): fails.append("darwin.py 缺失")
if not (B/"evolv-skill/SKILL.md").exists(): fails.append("evolv-skill 缺失")
if "個人 profile／技能進化" not in (B/"skill-gvnor/SKILL.md").read_text(): fails.append("gvnor 未收編 profile/進化列")
if "→ `skill-family` → `chain-skill`" in (B/"skill-family/SKILL.md").read_text(): fails.append("family 循環 hook 未修")
import os
if not pathlib.Path.home().joinpath("env-profile/generate-profile.sh").exists(): fails.append("env-profile kit 未 clone")
for f in fails: print("RED:",f)
print("GREEN" if not fails else "")
sys.exit(1 if fails else 0)
