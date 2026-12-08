---
name: opencode-keybinds
description: >
  Use when editing, reviewing or debugging OpenCode TUI keyboard shortcuts in
  cli.json: a key combo does nothing, two commands fight over one key, a default
  binding disappeared, or a binding works in one terminal but not another.
  Triggers: opencode 按鍵、按鍵組合沒有作用、keybinds、快捷鍵、cli.json keybinds、
  ctrl+alt 無效、alt 鍵沒反應、keybinding conflict、which-key.
---

# OpenCode Keybinds

Edit and debug TUI keybindings in `~/.config/opencode/cli.json` without guessing:
prove where a key goes before changing it.

**Core invariant:** a key that "does nothing" is either (a) bound to nothing in
the *effective* config, (b) shadowed by another command's binding, or (c) never
delivered as that key by the terminal. Diagnose in that order; never fix by
piling more alternatives onto the same broken combo.

## 1. Where bindings live

- `~/.config/opencode/cli.json` (or `$XDG_CONFIG_HOME/opencode/cli.json`) under
  `keybinds`. There is no project-local CLI config.
- The TUI watches the file: valid edits reload live, no restart. `/reload`
  forces a full reload.
- Inline override for testing:
  `OPENCODE_CLI_CONFIG_CONTENT='{"keybinds":{"input.move.left":"alt+h"}}' opencode`
- Authoritative defaults and every command ID:
  <https://opencode.ai/docs/cli/keybinds>. Never invent command IDs or key
  syntax; unknown IDs are silently ignored.

## 2. Binding syntax

```json
{
  "keybinds": {
    "leader": "ctrl+x",
    "input.move.left": "left,alt+h",
    "app.exit": ["ctrl+c", "ctrl+d"],
    "prompt.paste": { "key": "ctrl+v", "preventDefault": false },
    "help.show": false
  },
  "leader": { "timeout": 2000 }
}
```

- String, array of alternatives, or object (`key` / `event` / `preventDefault` /
  `fallthrough`).
- `<leader>` inside a binding refers to `keybinds.leader` (default `ctrl+x`).
- `"none"` or `false` disables.
- **Overriding an ID replaces its whole value.** `"session.page.up": "pageup"`
  removes the default `ctrl+alt+b` alternative. To keep one, restate all:
  `"session.page.up": "pageup,ctrl+alt+b"`.

## 3. Diagnose "this key does nothing"

### Step 1: effective config (no conflicts?)

```bash
cat ~/.config/opencode/cli.json
grep -rn "alt+h\|ctrl+alt+b" ~/.config/opencode/   # the combo in question
```

Build the effective map: user `keybinds` over defaults, one value per ID.
A combo appearing under two IDs is a conflict; the docs defaults count too.
If the combo is only in a context you are not in (e.g. input box binding
pressed while reading the transcript), that is also "nothing".

### Step 2: confirm the TUI context

`input.*` IDs apply to the prompt input box; `session.*` IDs apply to the
transcript. Press the key with the right pane focused, and with non-empty
input text (moving left in an empty field looks like nothing).

### Step 3: is the terminal even delivering that key?

Terminals encode modifiers as escape sequences; some combos are ambiguous.
Test raw delivery in a plain shell:

```bash
cat -v      # press the combo, read the bytes, Ctrl+C to exit
```

Known encodings (verified on VTE / GNOME Terminal):

| Pressed | Bytes | Meaning |
|---|---|---|
| `alt+h` | `^[h` (ESC h) | unambiguous: ESC prefix + letter |
| `ctrl+alt+b` | `^[^B` (ESC Ctrl-B) | ambiguous: alt+ctrl, alt+b or ESC then ctrl+b |
| `ctrl+alt+k` | `^[^K` | same ambiguity; which-key litmus test |

- VTE (GNOME Terminal) does **not** implement the kitty keyboard protocol; I
  verified `libvte-2.91.so` has no kitty strings. `ctrl+alt+字母` is unreliable
  there.
- OpenCode itself supports the kitty keyboard protocol (binary contains
  `kitty_keyboard`, `enableKittyKeyboard`); terminals like kitty, foot,
  wezterm, ghostty negotiate it and deliver `ctrl+alt+...` cleanly.
- Also rule out: window-manager grabs (grep the WM config), input-method
  interception, and non-US layouts with AltGr (Ctrl+Alt = AltGr).

### Step 4: check the layout/WM (Linux)

```bash
setxkbmap -query          # layout: us → no AltGr surprise
grep -rn "bind" ~/.config/hypr/   # any global grab of the combo?
```

## 4. Choose a reliable replacement

Prefer, in order: plain keys and arrows → `alt+字母` (ESC prefix, unambiguous)
→ `ctrl+字母` → `ctrl+alt+...` only on kitty-protocol terminals.

Check the docs table that the new combo is free under other IDs, then keep a
working alternative in the same binding (`"left,alt+h"`) so the feature never
depends on one encoding.

## 5. Apply and verify

1. Edit with a real JSON edit and validate:
   ```bash
   python3 -m json.tool ~/.config/opencode/cli.json >/dev/null && echo OK
   ```
2. Press the key in the TUI (live reload); test in the right context.
3. If it still fails, redo §3 Step 3 before trying yet another combo.

## Common rationalizations

| Excuse | Reality |
|---|---|
| The terminal must be eating it | Prove it with `cat -v`, don't assume |
| I'll just add another alternative key | If the combo is never delivered, more alternatives on the same combo don't help |
| Defaults merge with my override | They don't: one value per ID; restate alternatives you want to keep |
| It worked in kitty, so the config is right | Terminal-dependent: VTE encodes ctrl+alt differently |
| Unknown command ID will error | It is silently ignored; a typo looks like "nothing happened" |
