# Verification report — LightCraft 0.22.0

Scope: improved `lightcraft-manual-skill` in `lightcraft-manual-skill-improved`, verified against the **installed** LightCraft **0.22.0** on this Windows machine (`C:\Program Files\LightCraft`). The app was started with `--control 7980`; no photos were edited. The earlier report described a machine without LightCraft and is superseded.

## Runtime checks actually run

- `lightcraft-cli --version` → **0.22.0**.
- `lightcraft-cli commands --json` → **407 commands**; generated split `commands-edit.md` (**210**) + `commands-rest.md` (**197**) = 407; **42 namespaces**, including new `aiDefringe`.
- `lightcraft-cli controls --json` → **126 sliders**.
- `preset.list` → **41 built-in** presets, **10 groups**; `curve.presets` → 3; `export.presets` → 8.
- MCP `tools/list`:
  - headless `mcp --compact --demo`: **17 helpers**.
  - connect `mcp --compact --connect 127.0.0.1:7980`: **28 tools** = 17 helpers + 11 live-UI entries (`ui_inspect`/`inspect_ui`, `ui_screenshot`/`screenshot`, `set_ui`, `list_widgets`, `click`, `press_key`, `type_text`, `clipboard`, `pointer_gesture`).
- `aiDefringe.status` → model dir `%APPDATA%\LightCraft\defringe-models`, **model null**; `aiDefringe.toggle` fails with “AI Defringe needs a model”. `optics.aiDefringe` appears in `controls`, but `develop.get` in the 0.22.0 demo does **not** show it.
- Installed app paths: `C:\Program Files\LightCraft\lightcraft.exe` and `lightcraft-cli.exe`; not on `PATH`. Wrapper/launcher now check both `%LOCALAPPDATA%\Programs\ArtCraft\LightCraft` and `C:\Program Files\LightCraft`.
- `python -m py_compile` on all scripts → OK.
- `python scripts/validate-docs.py --json` → **0 errors, 0 warnings**. Counts reported: 407 commands, 126 sliders, 41 presets, 10 groups. `photo.renamePreview` now carries a CAUTION note; runtime destructiveness was not re-tested.
- `python scripts/refresh-reference.py --demo --check` → all generated files match (no drift), installed 0.22.0; latest release 0.22.0 up to date.
- Docs/HTML consistency check: every `docs/*/index.html` and `translations/README.*.md` has exactly one 0.22.0 new-feature paragraph and one row for each new reference (`naming.md`, `traps.md`, `mcp-tools.md`, `manifest.json`); parsed HTML has no tag mismatches or unclosed tags.
- Upstream gallery commit `41f9299` (“Replace river-heavy gallery with diverse city scenes”) is synced: README/docs/translations use the seven city scenes and the current images/settings.

## GitHub publication checks

- Pushed `main` HEAD **`ff2eda8`** (“Make hero copy manual-editing consistent across all languages”) to `https://github.com/ildargiv/lightcraft-manual-skill`.
- CI run **`46918953228`** → **success**: static checks, PowerShell parse/PSScriptAnalyzer, actionlint.
- Deploy Pages run **`46918953561`** → **success**. The live page at `https://ildargiv.github.io/lightcraft-manual-skill/` serves the updated title, manual-editing hero copy, “New in LightCraft 0.22.0” section, FAQ, localized pages and `llms.txt`.
- Repository description, homepage and topics are set for agent and search discovery (`ai-agent`, `claude-code`, `codex`, `llm`, `mcp`, `opencode`, `raw-editing`, `skill`, `photo-editing-agent`).

## Not verified / limitations

- AI Defringe runtime behavior is **not fully verified** because no `.onnx` model is installed. Only command availability/error behavior was checked.
- `optics.aiDefringe` persistence and rendering were not tested; use `aiDefringe.status`, not only `get_develop`.
- Live UI interactions (`click`, `pointer_gesture`, etc.) were verified as tool availability, not as end-to-end edit gestures.
- `photo.renamePreview` destructiveness remains unverified (CAUTION added).
- Example renders were not re-run in this check; only the gallery files/settings were synced.

## See also

`references/manifest.json`, `references/mcp-tools.md`, `references/traps.md`, `scripts/validate-docs.py`, `scripts/refresh-reference.py`, `CHANGELOG.md`.
