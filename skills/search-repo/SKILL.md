---
name: search-repo
description: Use when searching a GitHub repository for files, code, or content matching a keyword. Triggers on "search repo", "find in repo", "search codebase", "grep repo", or when the user wants to locate specific files or patterns in a GitHub repository.
---

# Search Repo

Search a GitHub repository for files, code, or content matching a keyword. Uses the GitHub API and local git tools.

## When to Use

- User wants to find files matching a keyword in a GitHub repo
- User wants to search code content across a repository
- User wants to locate specific patterns or configurations
- User mentions "search repo", "find in repo", "search codebase"

## Prerequisites

- `gh` CLI installed and authenticated (`gh auth status`)
- `git` installed
- Internet access (for GitHub API)

## Methods

### Method 1: GitHub Code Search (remote, no clone needed)

Search code content across a repository using GitHub's search API:

```bash
gh search code "<keyword>" --repo <owner>/<repo> --limit 20
```

Example:
```bash
gh search code "streamlit" --repo phycomp/oskill --limit 20
```

Output includes file paths and matching lines.

### Method 2: Clone + grep (local, full control)

Clone the repo and search locally with ripgrep:

```bash
git clone --depth 1 https://github.com/<owner>/<repo>.git /tmp/<repo>-search
cd /tmp/<repo>-search
grep -rn "<keyword>" --include="*.py" --include="*.md" --include="*.json" . | head -30
```

### Method 3: GitHub API (file tree search)

List all files and filter by name:

```bash
gh api repos/<owner>/<repo>/git/trees/main?recursive=1 --jq '.tree[].path' | grep -i "<keyword>"
```

### Method 4: Search specific file types

```bash
gh search code "<keyword>" --repo <owner>/<repo> --extension py --limit 20
gh search code "<keyword>" --repo <owner>/<repo> --extension md --limit 20
gh search code "<keyword>" --repo <owner>/<repo> --extension json --limit 20
```

## Workflow

1. **Determine search type**: content search (code) vs file name search (tree)
2. **Choose method**: Use Method 1 for quick remote search; Method 2 for complex patterns; Method 3 for file discovery
3. **Execute search**: Run the appropriate command
4. **Present results**: Show file paths, matching lines, and context
5. **Follow up**: Offer to read specific files or clone for deeper inspection

## Common Patterns

### Find all Python files using a library
```bash
gh search code "import streamlit" --repo <owner>/<repo> --extension py
```

### Find configuration files
```bash
gh api repos/<owner>/<repo>/git/trees/main?recursive=1 --jq '.tree[].path' | grep -iE "config|settings|\.env"
```

### Find files by name pattern
```bash
gh api repos/<owner>/<repo>/git/trees/main?recursive=1 --jq '.tree[].path' | grep -i "<pattern>"
```

### Search in a specific directory
```bash
gh search code "<keyword>" --repo <owner>/<repo> --path "skills/" --limit 20
```

## Gotchas

- GitHub code search has rate limits (30 requests/min for authenticated users)
- Large repos may not be fully indexed by GitHub search
- `--limit` caps results at 100 per query
- Binary files are not searchable
- The repo must be public or you must have access

## References

- GitHub CLI: `gh search code --help`
- GitHub API: `gh api repos/{owner}/{repo}/git/trees/{sha}?recursive=1`
