# file-distill

將本機文件蒸餾成可重用的 Markdown 筆記，預設只存放於本機根目錄 `~/`。

## Provenance

Derived from the third-party skill `file-distillation` by `shazamlll`
(upstream: https://github.com/shazamlll/file-distillation). This repository is a
renamed, locally adapted variant — `file-distillation` → `file-distll` → `file-distill`.

Credit and original license belong to the upstream authors. Local changes include
the skill name/frontmatter and output rule adaptation: distilled notes are written
to `~/` (本機根目錄) by default.

## Install

```bash
npx skills add phycomp/file-distill@file-distill -g -y
```

## Usage

Trigger on "提煉", "蒸餾", "distill", "condense", "extract reusable knowledge from a local document".

## Contents

- `SKILL.md` — distillation workflow and output format

## License

See upstream for original license terms.
