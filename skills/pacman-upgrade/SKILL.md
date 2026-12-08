---
name: pacman-upgrade
description: >
  Use when an Arch Linux `pacman -Syu` upgrade cannot be prepared or completed on
  this machine: dependency breakage ("無法準備事務處理 (無法滿足依賴關係)",
  "breaks dependency ... required by"), stale keyring / PGP signature errors,
  package Replace/Conflict prompts that --noconfirm answers wrongly, or leftover
  lib32/multilib packages pinning exact 64-bit versions. Triggers:
  pacman 無法升級、pacman -Syu 失敗、無法滿足依賴關係、breaks dependency、
  lib32 卡住升級、invalid signature、keyring 太舊、geocode-glib conflict、db.lck.
---

# Pacman Upgrade

Diagnose and unblock an Arch Linux full-system upgrade **without** downgrading
packages, adding `IgnorePkg`, or force-overwriting files.

**Core invariant:** a blocked upgrade is caused by (a) an installed package that
no longer exists upstream and pins an exact version (`=X.Y`) of a live package,
(b) an obsolete package the new one `Conflicts` with, or (c) a stale keyring.
Fix the *cause*; never freeze the system to keep the leftover package alive.

## 1. Baseline diagnostics

```bash
id; sudo -n true                 # can we sudo non-interactively?
df -h /                          # need a few GB free
ls -l /var/lib/pacman/db.lck      # stale lock? only remove if no pacman runs
pacman -Q archlinux-keyring pacman linux
sudo pacman -Sy                  # must exit 0 before anything else
```

Then reproduce the failure as a dry run — it lists targets without installing
and prints the exact dependency errors:

```bash
sudo pacman -Su --print 2>&1 | tail -20
```

## 2. Classify the error

| Symptom | Cause | Section |
|---|---|---|
| PGP / invalid signature / unknown trust | keyring older than repo packages | §3 |
| `無法準備事務處理 (無法滿足依賴關係)` / `breaks dependency` | installed package pins exact version of an upgraded package | §4 |
| `彼此衝突` / `conflicts with` during `-Syu` | new package Conflicts/Replaces an obsolete one; `--noconfirm` answers "no" to its removal | §5 |
| `db.lck` / database locked | stale lock file | remove only after confirming no pacman is running |
| 404 / mirror errors | mirror out of sync | switch mirror in `/etc/pacman.d/mirrorlist` |

## 3. Keyring first on stale systems

If packages fail signature verification, the keyring predates the packages:

```bash
sudo pacman -S archlinux-keyring
# still failing:
sudo pacman-key --populate archlinux
```

## 4. Version-pinning orphans (lib32 classic)

Symptom from `-Su --print`:

```
:: 正在安裝的 audit (4.2.2-1) 破壞了 lib32-audit 需要的依賴關係「audit=4.0.5」
```

Diagnose the suspect:

```bash
p=lib32-audit
pacman -Q "$p"
LC_ALL=C pacman -Qi "$p" | grep -E '^(Depends On|Required By)'
pacman -Si "$p"        # no output == package no longer exists in any repo
```

No repo entry → obsolete leftover. Fix:

1. Upgrade the repo package that drops the old dependency first, e.g.
   `sudo pacman -S lib32-systemd` (262.x no longer depends on `lib32-libcap`).
2. Remove the obsolete set **in one transaction** (they may depend on each
   other; pacman accepts mutually dependent removals):
   ```bash
   sudo pacman -R lib32-libcap lib32-pam lib32-audit lib32-libpcap
   ```
   Check `Required By` of each first. Plain `-R` (no `-s`) removes exactly the
   named packages and refuses if something live still needs them.
3. Re-run `sudo pacman -Su --print`; it should list packages with no errors.

## 5. Conflict / replacement prompts under `--noconfirm`

Symptom:

```
:: 使用 extra/geocode-glib 替換 geocode-glib-2？ [Y/n]
...
:: geocode-glib-3.26.4-6 與 geocode-glib-common-3.26.4-4 有衝突。刪除 geocode-glib-common 嗎？ [y/N] 錯誤：檢測到無法解決的軟體包衝突
```

`--noconfirm` answers YES to Replace but NO to "remove conflicting package".
Inspect both sides:

```bash
LC_ALL=C pacman -Si geocode-glib | grep -E '^(Conflicts|Replaces)'
LC_ALL=C pacman -Qi geocode-glib-common | grep -E '^(Required By|Depends On)'
```

If the conflicting package is required only by the package being replaced in
this same upgrade, remove it first, then upgrade:

```bash
sudo pacman -Rdd geocode-glib-common
sudo pacman -Syu --noconfirm
```

`-Rdd` skips dependency checks — use it only in this scenario, and only when
the next transaction restores the dependency.

## 6. Run the upgrade

```bash
sudo pacman -Syu --noconfirm
```

- The transaction is all-or-nothing: a failed prepare leaves the system unchanged.
- Fix one blocker at a time; re-run §1 after each fix.
- Kernel/systemd upgrades rebuild the initramfs in post-install hooks.

## 7. Verify

```bash
sudo pacman -Syu --noconfirm   # → 已無事可做 / nothing to do
sudo pacman -Dk               # → 沒有找到資料庫錯誤
pacman -Q linux systemd pacman
```

Report the new kernel version and advise a reboot.

## Common rationalizations

| Excuse | Reality |
|---|---|
| Downgrade `audit` so `lib32-audit` is happy | the lib32 package is dead upstream; downgrading a live package drops security fixes |
| Add `IgnorePkg = audit libcap libpcap` | freezes the whole system behind three abandoned packages |
| Use `-Rdd` liberally | skips dep checks; can break a package that nothing replaces afterwards |
| `--overwrite` the conflicting files | a file conflict is not a dependency conflict; fix package ownership first |
| `rm db.lck` immediately | only safe when no pacman process is running |
