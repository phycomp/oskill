import pathlib, sys
B=pathlib.Path("/home/josh/oskill/skills")
def r(n): return (B/n/"SKILL.md").read_text(encoding="utf-8")
fails=[]
gv=r("skill-gvnor")
if "入口" not in gv or "impl-skill" not in gv: fails.append("gvnor 未宣告入口/impl 落點")
if "audit-skill" not in gv: fails.append("gvnor 未指向 audit 終端")
impl=r("impl-skill")
if "退役" not in impl: fails.append("impl-skill 未吸收 crud 退役程序")
crud=r("skill-crud")
if len(crud.splitlines())>=40: fails.append("skill-crud 未降 thin alias")
chain=r("chain-skill")
if len(chain.splitlines())>=40: fails.append("chain-skill 未降 thin alias")
for f in fails: print("RED:",f)

# 方案 A 補回：references 必須存在且含關鍵字（附加斷言，失敗即 exit 1）
import pathlib as _p
_B=_p.Path("/home/josh/oskill/skills")
_extra=[]
if "micro-test" not in (_B/"impl-skill/references/eval-and-microtest.md").read_text(): _extra.append("impl references 缺 micro-test")
if "Chinese conversion" not in (_B/"skill-gvnor/references/chain-refactor-appendix.md").read_text(): _extra.append("gvnor references 缺 Chinese conversion")
if _extra:
    [print("RED:",x) for x in _extra]; raise SystemExit(1)
print("GREEN-A: references 已補回")

print('GREEN' if not fails else '')
raise SystemExit(1 if (fails or _extra) else 0)
