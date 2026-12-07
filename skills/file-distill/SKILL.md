---
name: file-distill
description: Use when the user asks to 提炼, 蒸馏, distill, condense, refine, or extract reusable knowledge from a local document into a Markdown note on the local machine.
---

# File Distillation

## Overview

Turn a source document into a concise, reusable Markdown note and save it to the local home root directory `~/` (本機根目錄). Do not write the distilled note into project folders, Obsidian/CareerOS trees, or other locations unless the user explicitly gives a different destination.

Stop for user confirmation whenever the source appears unclear, possibly wrong, unsafe to publish, or ambiguous in how it should be distilled.

## Workflow

1. Resolve the source path from the user's message.
   - Accept absolute paths, relative paths from the current workspace, and quoted file paths.
   - If multiple plausible documents match, ask the user which one to use before reading content.
   - If no document can be found, report the paths checked and ask for a valid path.

2. Read the document completely.
   - Preserve headings, links, code blocks, tables, and frontmatter as context while analyzing.
   - Do not rewrite or overwrite the source document.

3. Check content quality before distilling.
   - Stop and ask for confirmation if a claim appears factually suspicious, internally inconsistent, unsupported by nearby context, garbled, mistranscribed, or logically unclear.
   - Stop if key terms, names, dates, numbers, file references, or causal claims look ambiguous.
   - For current or high-stakes factual claims, verify with reliable sources when appropriate and cite the source in the confirmation question.
   - Do not silently "fix" uncertain claims. Ask concise, concrete questions and wait for the user.

4. Confirm the output target.
   - Default target is `~/` (本機根目錄).
   - Do not pick a subdirectory by yourself. Only use a different destination when the user explicitly specifies it.

5. Distill the note.
   - Keep the durable knowledge, decisions, frameworks, definitions, reusable procedures, and source-specific insights.
   - Remove filler, repeated phrasing, chatty transitions, raw brainstorming noise, and one-off execution details.
   - Preserve useful links, citations, commands, examples, and code snippets when they support future reuse.
   - Use clear Markdown headings and concise bullets. Prefer Chinese output if the source or user request is Chinese; otherwise match the source language.
   - Add a short "來源" or "Source" line pointing to the original document path.
   - If evidence is missing, write `result needs evidence` rather than inventing metrics.
   - For project-like material, include role/context, constraints, contribution/decisions, results (or evidence gaps), and next step.
   - For interview-like material, include Situation, Task, Action, Result, follow-up details, and sanitization checks.
   - For public-facing material, keep only public-safe content and use generalized business or technical context.

6. Write the distilled Markdown file.
   - Save it directly in `~/`.
   - Choose a clear filename that avoids collisions. If a file exists, create a timestamped or disambiguated filename rather than overwriting.
   - Add lightweight frontmatter when useful.
   - After writing, report the output path, classification/assumptions (if any), and any unresolved questions.

## Confirmation Gate

Ask the user before continuing when any of these appear:

- Content may be wrong or misleading.
- Meaning depends on missing context.
- Distillation would require deleting nuance that may be important.
- The output could be public-facing but public safety is uncertain.
- The user gives a destination that conflicts with the default `~/` rule or is ambiguous.

When asking, quote or summarize only the smallest relevant excerpt and give the concrete decision needed. Continue only after the user answers.

## Output Shape

A typical distilled note should use this structure when it fits the content:

```markdown
---
source: "<original path>"
distilled: true
created: YYYY-MM-DD
updated: YYYY-MM-DD
confidentiality: private | sanitized | public
tags:
  - distilled
---

# <Concise Knowledge Title>

來源：<original path>

## 核心觀點

- ...

## 可複用方法

- ...

## 關鍵細節

- ...
```

Adapt headings to the document. Do not force empty sections.

## Common Mistakes

- Treating distillation as a generic summary. The output should be reusable knowledge, not just a shorter abstract.
- Saving to a project/CareerOS/Obsidian folder by habit. Default destination is `~/` unless the user explicitly overrides.
- Correcting suspicious claims silently. Stop and ask.
- Overwriting existing notes. Avoid collisions.
- Marking a note public when it contains private/internal details.
- Omitting the source path, which makes the distilled note hard to audit.
