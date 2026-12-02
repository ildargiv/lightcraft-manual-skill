# Changelog

All notable changes. Versioning: skill version independent of LightCraft version. LightCraft 0.22.0.

## [0.22.0] — 30.11.2026

### Added / synced
- Installed LightCraft **0.22.0** (released 28.11.2026); regenerated `commands-edit.md`, `commands-rest.md`, `controls.md`, `presets.md`, `manifest.json` from the installed CLI.
- Counts: **407 commands**, **126 sliders**, **42 namespaces**, 41 presets (10 groups), 3 curve presets, 8 export presets, 7 examples.
- **AI Defringe**: 9 `aiDefringe.*` commands, `optics.aiDefringe` slider 0..100, `.onnx` model install/inspect/remove, per-photo `toggle`/`make`/`status`. Documented as explicit-request automation with manual `optics.ca*`/`defringe*` alternatives.
- **SAM 3**: `segment.settings {runOn:"auto"|"cpu"}`, `segment.model.status.backend`; CPU inference ~3× faster.
- **Bursts**: `photo.moveToBurst` manual arrangement of Assisted Culling bursts.
- **Print templates**: `print.template.folder.create/delete/rename`, `print.template.move`.
- **Rendering**: Process V13/V14 notes (Shadows, negative Texture, Global wheel, Heal at spot edge, V9 warm-green WB fallback, full-size RAW demosaic); `develop.updateProcess` remains forbidden without request.
- **Export**: Lanczos-3 downscale, Gaussian luma unsharp mask, HDR PNG via shared encoder, gain map via `craft-gainmap`, shutter precision.
- **Security/library**: bounded token/XMP expansion, safer sidecar reads, brush-dab budget, duplicate `.lrcat` rejection, catalog index checks, ~240 MB less per 1M photos.
- **Upstream gallery**: synced commit `41f9299` “Replace river-heavy gallery with diverse city scenes” — seven city examples (river HDR, blue-hour flower shop, bell tower, old town, golden moose, night bokeh, evening street) in README, docs and translations.
- **MCP facts**: headless `--compact` has **17 helpers**; connect mode adds **11 live-UI entries** (28 total in `tools/list`); `command_list` 407.
- **Install-path fix**: wrapper and app launcher now find `lightcraft-cli`/`lightcraft` in both `%LOCALAPPDATA%\Programs\ArtCraft\LightCraft` and `C:\Program Files\LightCraft` (MSI all-users install), plus `LIGHTCRAFT_CLI`/`LIGHTCRAFT_APP`.

### Updated docs
- `SKILL.md`, `SKILL.en.md`, `README.md`, translations/docs pages updated to 0.22.0, 407 commands, 126 sliders.
- `references/addons.md`, `library.md`, `traps.md`, `develop-json.md`, `export.md`, `manual-editing.md`, `mcp-tools.md`, `manifest.json` updated for 0.22.0 features.
- `verification/REPORT.md` refreshed for the installed 0.22.0 runtime.

## Earlier quality rework — 0.21.1 baseline

### Fixed (correctness)
- `references/develop-json.md`: partial-merge example `detail` camelCase → **snake_case**; clarified `values` vs `settings`; added `naming.md`.
- `references/manual-editing.md` §0 `detail` → snake_case; `tylko→только`; `PLAСТИК→ПЛАСТИК`.
- `SKILL.md`: `обзорсторонних→обзор сторонних`; `114→125` sliders; `9→10` preset groups; `mcp --compact --connect 127.0.0.1:7980`; `mcp --connect→mcp --compact --connect`; `mcp-tools.md`.
- `references/addons.md`: `модели,сторонние→модели, сторонние`.
- `references/library.md`: `YuNet ... версия yunet-2023mar` tautology.
- `references/commands-edit.md`: bare backtick `photo.cycleFlag` shortcut escaped; `photo.renamePreview` CAUTION; no 2000 truncation in regenerated output.
- `scripts/mcp-connect.py`: docstring no longer falsely claims `os.execv`; inherit-stdio byte-exact explanation; `subprocess.call`.
- `scripts/addon-inventory.py`: `--connect=HOST:PORT` (not bare `--connect` + ids).
- `scripts/refresh-reference.py`: `curve.presets`+`export.presets` not hardcoded; fallback; `--demo/--connect/--check/--version-only`; `shutil.which`; `PYTHONUTF8`; `LIGHTCRAFT_*`; `LIGHTCRAFT_RELEASE_REPO`; no truncation; markdown escaping; atomic write; `manifest.json`; generated date; `app.export`.
- `scripts/start-lightcraft-app.ps1`: `EndConnect`; `Dispose`; `-WindowStyle`; `Resolve-Path`; `LIGHTCRAFT_*`; PS5.1 `Start-Process` quoting note + PS7.3 `-Native`; `Kill`.
- `LIGHTCRAFT_LENSFUN_DIR/URL` (not `LENSUN`).
- Removed `_comment` from shipped `examples/settings/*.json` + `docs/examples/settings/*.json`.
- `docs/examples` synced.
- CRLF/UTF-8: `.gitattributes`, `.editorconfig`.

### Added
- `references/naming.md` (3-system naming map)
- `references/traps.md` (compact traps)
- `references/mcp-tools.md` (17 headless helpers + 11 live UI in connect = 28 total; verify `tools/list`)
- `references/manifest.json` (generated; counts, version, naming)
- `scripts/validate-docs.py` (UTF-8/JSON/naming/links/counts/scripts; `--json`; exit code)
- `scripts/verify-examples.py` (JSON + `lightcraft-cli render` + ffprobe + `hdrgm` + SSIM-note; `--strict/--no-render/--ssim/--connect/--json`)
- `.github/workflows/ci.yml` (py_compile, pytest?, validate-docs, verify-examples, UTF-8, markdown, link, drift, PSScriptAnalyzer?, actionlint; separate `lightcraft.yml` needs LightCraft)
- `.gitattributes`, `.editorconfig`
- `CHANGELOG.md`, `NOTICE`
- `examples/LICENSE` (clarify example-photo usage)
- `SKILL.en.md` (English mirror skeleton)
- install notes for OpenCode / Claude Code / Codex

### Not changed (doctrine)
Manual-not-automatic; pipeline order; guardrails; 41 presets numeric; HDR; masks; `command_list` source; generated+handwritten split.
