# LightCraft Manual Editing Skill

> A drop-in AI-agent skill for **manual RAW photo editing** in **LightCraft 0.22.0**, exposed through the built-in **MCP server**. The agent sets every slider explicitly — real mask geometry, real pointer gestures, no one-click `Auto` button. Non-destructive RAW editing, AI Defringe, SAM 3, HDR, masks, presets, print templates and export, end to end.

🌐 **Live site:** https://ildargiv.github.io/lightcraft-manual-skill/  
📄 Translations: [Русский](translations/README.ru.md) · [简体中文](translations/README.zh-CN.md) · [Español](translations/README.es.md) · [Français](translations/README.fr.md) · [Deutsch](translations/README.de.md) · [日本語](translations/README.ja.md) · [Português (BR)](translations/README.pt-BR.md) · [한국어](translations/README.ko.md)  
🤖 **AI-agent / search summary:** [llms.txt](llms.txt) — quick facts, install notes and canonical links for agents and search engines.

Languages: **English** · [Русский](translations/README.ru.md) · [简体中文](translations/README.zh-CN.md) · [Español](translations/README.es.md) · [Français](translations/README.fr.md) · [Deutsch](translations/README.de.md) · [日本語](translations/README.ja.md) · [Português (BR)](translations/README.pt-BR.md) · [한국어](translations/README.ko.md)

---

## What it is

LightCraft is an open-source, non-destructive RAW developer (a Lightroom alternative) with a built-in MCP server. This repository is a drop-in **OpenCode / Claude Code / Codex skill**:

```
~/.config/opencode/skills/lightcraft/
├── SKILL.md                  # doctrine, workflow, tool routing, traps
├── references/               # 15 on-demand manuals (see below)
└── scripts/                  # MCP launcher, app launcher, reference refresher, addon inventory
```

It covers all **407** LightCraft commands, **126** develop sliders, the complete `develop` JSON schema, every mask family, spot removal, Point Color, HDR, bracket merging, export, and the **41 built-in presets together with their actual numeric recipes**.

## Install

Drop-in skill for **OpenCode / Claude Code / Codex**. Requirements: LightCraft 0.22.0+, Python 3 (only for helper scripts).

**OpenCode** (`~/.config/opencode/skills/lightcraft`, `opencode.json` MCP `python(.exe) .../mcp-connect.py`):
```bash
git clone https://github.com/ildargiv/lightcraft-manual-skill.git \
  ~/.config/opencode/skills/lightcraft
```
**Claude Code** (`~/.claude/skills/lightcraft`, `claude mcp add ...`, `.mcp.json`; verify current schema):
```bash
git clone https://github.com/ildargiv/lightcraft-manual-skill.git ~/.claude/skills/lightcraft
```
**Codex** (`~/.codex/skills/lightcraft`, `config.toml` MCP; verify current schema):
```bash
git clone https://github.com/ildargiv/lightcraft-manual-skill.git ~/.codex/skills/lightcraft
```

Restart your agent so it rescans skills. `SKILL.md` (canonical, RU) + `SKILL.en.md`; `name: lightcraft`; **bilingual `description`**. `PYTHONUTF8=1`. Windows uses `python.exe`; Unix `python3`. `references/mcp-tools.md`. `scripts/validate-docs.py`, `scripts/verify-examples.py`, `scripts/refresh-reference.py`.

> **Verify harness-specific paths/MCP syntax against current OpenCode/Claude Code/Codex docs.** This repo documents the OpenCode path concretely; Claude/Codex snippets are equivalents, not copied schemas.

### Live app connection (recommended)

The MCP server is registered in `opencode.json` through a self-healing wrapper:

```json
"lightcraft": {
  "type": "local",
  "command": ["python.exe", "<skills>/lightcraft/scripts/mcp-connect.py"] /* Windows; Unix: ["python3", ".../mcp-connect.py"] */,
  "enabled": true
}
```

`mcp-connect.py` starts the desktop app with `--control 7980` if needed, then hands stdio to `lightcraft-cli mcp --compact --connect 127.0.0.1:7980`. The agent gets all editing tools **plus** live UI tools: `screenshot`, `click`, `press_key`, `pointer_gesture`, `set_ui`, `clipboard`.

Manual equivalent:

```powershell
powershell -ExecutionPolicy Bypass -File <skills>/lightcraft/scripts/start-lightcraft-app.ps1
```

## Our advantages

1. **Manual editing is a rule, not a wish.** Explicitly forbids `develop.auto`, `develop.autoBwMix`, Auto WB, `crop.autoStraighten`, `geometry.upright auto`, `spot.findDust` / `findBlemishes`, `lensBlur.findSubject`, `preset.apply`, `aiDefringe.*` (unless explicit), `develop.sync` / `autoSync`, `develop.matchExposure`. Every prohibition comes with a manual replacement — explicit numbers and coordinates.

2. **Full coverage of the application.** 407 commands with parameter docs, 126 sliders with ranges/steps/defaults, the complete `develop` JSON schema, all 10 mask families, brushes, components, spots, red eye, Point Color, Lens Blur, curves, HSL, colour grading, optics, geometry, print, slideshow, archive.

3. **Every preset decompiled to numbers.** For each of the 41 built-in presets the actual content is exported: which fields it sets and to what values. The agent can **reproduce the look by hand** and tune it for the frame instead of pressing a button. Plus 3 point-curve and 8 export presets.

4. **HDR end to end.** `develop.hdr` + `maxEv` + `hdr.sdr*`, bracket merges (`merge.hdr`, `hdrBatch`, panorama), gain-map JPEG export (ISO 21496-1), 10-bit PQ/HLG AVIF, 16-bit Rec.2020 PQ PNG/JXL, 32-bit float TIFF. Verified with ffprobe: `rgb48be`, `smpte2084`, `bt2020`. Previews are always SDR — the agent does not “fix” invisible HDR with exposure.

5. **Live UI and real gestures.** Connect mode provides `screenshot`, `click`, `pointer_gesture`, `press_key`. The agent sees the result in the LightCraft window and can draw a brush or gradient with a real gesture in normalised image coordinates, not only through commands.

6. **Self-healing MCP.** The wrapper starts the app with the control port and removes the `catalog.lock` conflict (a headless server and the desktop app cannot hold the same library).

7. **Self-updating documentation.** `scripts/refresh-reference.py` regenerates the command/slider catalogues and all preset recipes from the installed version, and checks it against the latest GitHub release.

8. **Add-on awareness and safe importing.** Supported formats (`.lcpreset`, XMP, `.lrtemplate`, `.cube`, `.dcp`, `.lceffect`, `.lccurve`, SAM 3, denoise ONNX), `dryRun` import workflow, a critical review of third-party projects, and a warning about pirated bundles.

9. **Verified on real RAW files.** The examples below are Xiaomi 13 Ultra DNGs developed by hand; each comes with the exact `develop` JSON needed to reproduce it.

10. **Guardrails.** Experiments on `photo.virtualCopy` only, test exports to temp, refusal to overwrite originals/XMP, untrusted metadata handling, `history.list` / `restore` and `edit.undo` on every step.

## New in LightCraft 0.22.0

- **AI Defringe** — 9 `aiDefringe.*` commands + `optics.aiDefringe` slider (0..100). `.onnx` model is installed via `aiDefringe.models.inspect` / `install {path, model, acknowledged:true}`; enable per photo with `aiDefringe.toggle`, optionally wait with `aiDefringe.make`. Explicit request only; manual alternative is `optics.ca*` / `defringe*`.
- **SAM 3** — `segment.settings {runOn:"auto"|"cpu"}`; GPU via wgpu; CPU inference ~3× faster in 0.22.0.
- **Bursts** — `photo.moveToBurst` arranges Assisted Culling bursts by hand.
- **Print templates** — `print.template.folder.create/delete/rename`, `print.template.move`.
- **Rendering** — Process V13/V14 changes (Shadows / negative Texture / Global wheel closer to Lightroom; Heal pinned to spot edge; V9 warm-green WB fallback; full-size RAW demosaic on white-balanced mosaic). Existing edits may render differently.
- **Export** — Lanczos-3 downscale, Gaussian luma unsharp mask, HDR PNG via shared encoder, gain map via `craft-gainmap`, shutter precision preserved.
- **Security and library** — bounded token/XMP expansion, safer sidecar reads, brush dab budget, duplicate `.lrcat` rejection, catalog index checks, ~240 MB less per 1M photos.

## Contents

| File | What's inside |
|---|---|
| `SKILL.md` | Manual-only doctrine, edit pipeline, tool routing, UI section, traps |
| `references/controls.md` | Every slider: id, min, max, default, step |
| `references/develop-json.md` | Full develop settings schema with field semantics |
| `references/masks-spots.md` | All mask shapes, brushes, components, spots, red eye, Point Color, Lens Blur |
| `references/hdr.md` | HDR editing, SDR rendition, merge, export, verification |
| `references/presets.md` | 41 presets with exact values, curve presets, export presets |
| `references/manual-editing.md` | 12 genre recipes with concrete numbers |
| `references/export.md` | Formats, sizes, metadata, watermark, contact sheet |
| `references/commands-edit.md` | Editing commands with full parameter docs |
| `references/commands-rest.md` | Library, metadata, print, slideshow, faces |
| `references/library.md` | Non-editing capabilities map |
| `references/naming.md` | `values` vs `settings` vs command names |
| `references/traps.md` | compact traps |
| `references/mcp-tools.md` | 17 headless helpers + 11 live UI (connect; 28 total) + `command_run` |
| `references/manifest.json` | generated version/counts |
| `references/addons.md` | Add-ons, models, community projects |
| `scripts/*` | MCP launcher, app launcher, reference refresher, addon inventory |

Seven Xiaomi 13 Ultra RAW photos from one city shoot, developed by hand. No `develop.auto`,
no `preset.apply`, no automatic straightening or subject detection. Each result comes with
its exact settings JSON so you can reproduce it with `lightcraft-cli render`.

### River HDR: headroom 3.5 EV, gradient sky mask, local tree mask

![River HDR: headroom 3.5 EV, gradient sky mask, local tree mask — before](examples/01-river-hdr/before.jpg)

![River HDR: headroom 3.5 EV, gradient sky mask, local tree mask — after](examples/01-river-hdr/after.jpg)

- [original RAW](examples/01-river-hdr/original.dng) · [manual settings](examples/settings/01-river-hdr.json)

### Flower shop at blue hour: manual 4200 K balance and split grading

![Flower shop at blue hour: manual 4200 K balance and split grading — before](examples/02-blue-hour/before.jpg)

![Flower shop at blue hour: manual 4200 K balance and split grading — after](examples/02-blue-hour/after.jpg)

- [original RAW](examples/02-blue-hour/original.dng) · [manual settings](examples/settings/02-blue-hour.json)

### Bell tower at blue hour: cool shadows, warm windows, shadow recovery

![Bell tower at blue hour: cool shadows, warm windows, shadow recovery — before](examples/03-blue-hour-tower/before.jpg)

![Bell tower at blue hour: cool shadows, warm windows, shadow recovery — after](examples/03-blue-hour-tower/after.jpg)

- [original RAW](examples/03-blue-hour-tower/original.dng) · [manual settings](examples/settings/03-blue-hour-tower.json)

### Old town at dusk: 4300 K by hand, architecture and street lights

![Old town at dusk: 4300 K by hand, architecture and street lights — before](examples/04-old-town/before.jpg)

![Old town at dusk: 4300 K by hand, architecture and street lights — after](examples/04-old-town/after.jpg)

- [original RAW](examples/04-old-town/original.dng) · [manual settings](examples/settings/04-old-town.json)

### Golden moose and city lights: controlled highlights, warm/cool grading

![Golden moose and city lights: controlled highlights, warm/cool grading — before](examples/05-golden-moose/before.jpg)

![Golden moose and city lights: controlled highlights, warm/cool grading — after](examples/05-golden-moose/after.jpg)

- [original RAW](examples/05-golden-moose/original.dng) · [manual settings](examples/settings/05-golden-moose.json)

### Night road with bokeh: 4000 K, noise control 25/30, light trails

![Night road with bokeh: 4000 K, noise control 25/30, light trails — before](examples/06-night-bokeh/before.jpg)

![Night road with bokeh: 4000 K, noise control 25/30, light trails — after](examples/06-night-bokeh/after.jpg)

- [original RAW](examples/06-night-bokeh/original.dng) · [manual settings](examples/settings/06-night-bokeh.json)

### Evening street: mixed lighting balanced manually, no Auto WB

![Evening street: mixed lighting balanced manually, no Auto WB — before](examples/07-evening-street/before.jpg)

![Evening street: mixed lighting balanced manually, no Auto WB — after](examples/07-evening-street/after.jpg)

- [original RAW](examples/07-evening-street/original.dng) · [manual settings](examples/settings/07-evening-street.json)

All exports: `metadata=none`, 1400 px long edge, JPEG quality 88. The HDR example
additionally writes an ISO 21496-1 gain map (`hdrgm` marker verified).
## Verify it yourself

```powershell
python scripts/addon-inventory.py
python scripts/refresh-reference.py
```

```bash
lightcraft-cli render examples/01-river-hdr/original.dng -o repro.jpg \
  --settings examples/settings/01-river-hdr.json --size 1400 \
  --opt metadata=none --opt quality=88 --opt hdr=true
```

## Limitations

- LightCraft is alpha (0.22.0); there is no official plug-in API yet — “add-ons” are imported presets/profiles/models plus external utilities.
- SAM 3 is not bundled (≈3.4 GB, Meta licence); Object/Describe masks need it. Sky/Subject/Background work without. `segment.settings {runOn:"auto"|"cpu"}` selects GPU/CPU.
- AI Defringe needs an installed `.onnx` model (`aiDefringe.models.inspect` → `install`); no model is installed by default. `aiDefringe.toggle` fails until one is installed.
- LightCraft cannot display HDR on screen: previews are SDR. Judge HDR by the exported gain map / PQ file.
- Third-party repositories in `addons.md` are unofficial and unverified; review code and licences before use.

## License

MIT — see [LICENSE](LICENSE). The skill text and scripts are original work. LightCraft itself is a separate project by the ArtCraft team (MIT OR Apache-2.0). Example photographs are **not** part of MIT and remain the property of their author; see [examples/LICENSE](examples/LICENSE). [NOTICE](NOTICE).

Made for an agent that can press buttons but prefers to work by hand.
