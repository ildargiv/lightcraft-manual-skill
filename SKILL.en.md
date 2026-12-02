# LightCraft — manual editing via MCP (English mirror)

LightCraft **0.22.0** non-destructive RAW editor (released 28.11.2026). MCP connect mode: `lightcraft-cli mcp --compact --connect 127.0.0.1:7980`, app `--control 7980`, `scripts/mcp-connect.py`, `scripts/start-lightcraft-app.ps1`. Library `%USERPROFILE%\Pictures\LightCraft Library`. **17 headless helpers; connect adds 11 live-UI entries (28 in `tools/list`); `command_list` 407; `command_batch`.** Live UI only in connect. `PYTHONUTF8=1`. `LIGHTCRAFT_*`.

## Main principle: by hand, not automation
**Forbidden automatic** `develop.auto`, `develop.autoBwMix`, `develop.wb{mode:auto}`, `crop.autoStraighten`, `geometry.upright{mode:auto}`, `spot.findDust`, `spot.findBlemishes`, `lensBlur.findSubject`, `photo.analyze`, `pickBest`, `develop.autoSync`, `develop.sync`, `develop.matchExposure`, `preset.apply` (unless explicit + hand-tune), `aiDefringe.*` (unless explicit), `super_resolution`, `stack.auto`, `develop.updateProcess`, `merge.* autoSettings`. Replacements `set_develop`, `wbPick`, `crop{angle}`, `geometry`, `spot.add`, mask, numbers from `references/presets.md`. Technical exceptions import/export/select/rate/flag/label/metadata/undo/history/`denoise.toggle`/`mask.refine`. 

## Workflow
`doc_inspect`→`get_develop`/`list_controls`→`render_preview` (SDR; look)→pipeline edits (`command_batch` 3–8; one undo)→`render_preview` verify `get_develop`→`export`. Experiments `photo.virtualCopy`. `history.*`/`edit.undo`. Don't modify user's photos.

## Pipeline order
`profile→wb→light→curve→color/mixer/bw→grading→effects→detail→optics→geometry/crop→masks/spots/redeye→lens blur→HDR→grain/vignette→export`.

## New in 0.22.0
- **AI Defringe** — 9 `aiDefringe.*` commands + `optics.aiDefringe` Amount 0..100. Install `.onnx` with `aiDefringe.models.inspect {path}` → `aiDefringe.models.install {path, model, acknowledged:true}`; enable one photo with `aiDefringe.toggle {id, enabled:true}` (Amount 100), wait with `aiDefringe.make {id}`; `aiDefringe.status` shows model/state. Explicit request only; manual alternative `optics.caRed/caBlue`, `optics.defringePurple/Green`, `optics.remove_ca` (settings).
- **SAM 3** — `segment.settings {runOn:"auto"|"cpu"}`; `segment.model.status` shows `backend`; CPU inference ~3× faster.
- **Bursts** — `photo.moveToBurst` arranges Assisted Culling bursts by hand (`burst:"new"`/`null`; one undo).
- **Print templates** — `print.template.folder.create/delete/rename`, `print.template.move`; “User Templates” cannot be deleted/renamed.
- **Rendering** — Process V13/V14: Shadows / negative Texture / Global wheel closer to Lightroom; Heal pinned to spot edge; V9 warm-green WB fallback; full-size RAW demosaic on white-balanced mosaic. Existing edits may render differently; do not call `develop.updateProcess` without a request.
- **Export** — Lanczos-3 downscale, Gaussian luma unsharp mask, HDR PNG via shared encoder, gain map via `craft-gainmap`, shutter precision preserved.
- **Security/library** — bounded token/XMP expansion, safer sidecar reads, brush-dab budget, duplicate `.lrcat` rejection, catalog index checks, ~240 MB less per 1M photos.

## Naming (see references/naming.md)
`set_develop {values}` flat slider ids camelCase; `set_develop {settings}` nested snake_case; commands camelCase. `values`≠`settings`. `hdr.maxEv`↔`max_ev`. `detail.sharpenAmount`↔`sharpen_amount`. `wb` Kelvin trap. deep-merge; arrays replaced. `controls.md` generated; **126 sliders**; `command_list`. `scripts/validate-docs.py`.

## HDR
`develop.hdr {enabled,maxEv}`; `hdr.*`; `render_preview` SDR; `export {hdr:true}` only `hdr.enabled`; JPEG ISO21496-1 gain map `hdrgm`; AVIF10 PQ/HLG; PNG/JXL16 Rec2020 PQ; TIFF32 float; `merge.* autoSettings=false`. `references/hdr.md`.

## References
`SKILL.md` (RU full); `references/{controls,develop-json,naming,masks-spots,hdr,presets,manual-editing,export,commands-edit,commands-rest,library,addons,traps,mcp-tools}.md`; `references/manifest.json`.

## Install
OpenCode `~/.config/opencode/skills/lightcraft`; MCP `python(.exe) ...mcp-connect.py`; LightCraft 0.22.0+; Python 3. Claude Code/Codex see README. If `lightcraft-cli` is not on `PATH`, set `LIGHTCRAFT_CLI`; the wrapper checks `%LOCALAPPDATA%\Programs\ArtCraft\LightCraft` and `C:\Program Files\LightCraft`.

*(This is an English mirror skeleton; `SKILL.md` remains canonical full Russian. Verify against app.)*
