# MCP helpers + live UI (LightCraft 0.22.0)

**Authoritative source = `tools/list`.** Headless `lightcraft-cli mcp --compact --demo` returns **17 helper tools**. Connect mode (`lightcraft-cli mcp --compact --connect 127.0.0.1:7980`) returns **28 tools**: the same 17 plus **11 live-UI entries** (9 functions; `ui_inspect`/`inspect_ui` and `ui_screenshot`/`screenshot` are aliases/variants). Everything else is a command via `command_run`/`run_command` or the dynamic `cmd_<id>` aliases.

## 17 headless helpers

| helper | args | does | notes |
|---|---|---|---|
| `command_list` | `{filter?, enabled_only?}` | every command with id, label, menu, shortcut, parameter doc, enabled state | source of truth; includes UI commands in connect |
| `list_commands` | `{filter?}` | same catalogue, filter only | alias variant of `command_list` |
| `command_run` | `{id, params?}` | run any command by id | `id` field |
| `run_command` | `{command, params?}` | same, command-name field | alias variant of `command_run` |
| `command_batch` | `{steps:[{id,params?}], stop_on_error?}` | run several commands in order; default stops on first error | returns `{completed, failed, results}` |
| `doc_inspect` | `{}` | library state: source, filter, sort, selection, active photo, undo/redo labels + catalog stats | JSON; does not change selection |
| `get_develop` | `{id?}` | full `develop` JSON of a photo | snake_case keys; reads without changing selection |
| `set_develop` | `{id?, values?, settings?, label?}` | edit one photo: `values` = slider ids (`light.exposure`), `settings` = partial `develop` JSON deep-merge | `id` makes that photo active; each call is one undo step |
| `list_controls` | `{section?}` | every develop slider: id, label, section, min, max, default, current value | for the active photo; ids are camelCase |
| `apply_preset` | `{preset, ids?, amount?}` | apply a develop preset to selection/ids at amount 0..200 (default 100) | explicit request only; hand-tune afterwards |
| `crop` | `{id?, rect?, angle?, reset?}` | set crop rect `[x0,y0,x1,y1]` in 0..1 straightened coordinates, or crop angle/reset | `id` makes active; at least one of rect/angle/reset |
| `render_preview` | `{id?, max_side?, format?}` | render current develop settings, cropped, as an image | SDR; default long edge 1024, max 4096; default png; no file, selection unchanged |
| `render_photo` | `{id?, size?, format?, path?}` | render and optionally save the image | `path` overwritten; catalogued original/XMP refused |
| `export` | `app.export` args | render/write one photo (`path`) or batch (`dir`) | same encoder as `app.export`; no overwrite of original/XMP; HDR with `hdr:true` |
| `import` | `{paths, mode?, destination?, organize?, rename?, album?, onDeleted?}` | add/copy/move files into the library | recursive folders; first imported photo becomes active |
| `query_photos` | `{filter?, sort?, limit?, offset?}` | list photos (id, file, size, rating, flag, edited…) | without filter/sort uses current view; default limit 200 |
| `select_photos` | `{ids, active?, mode?}` | set selection; active photo is `active` or first id | `mode`: replace/add/toggle/range |

**Dynamic aliases:** `command_list` says each command id is also callable as a tool `cmd_<id with . replaced by _>` or through `command_run`/`run_command`. These `cmd_*` aliases are not separate rows in the static 17-tool list.

## 11 live-UI entries (connect only)

| tool | args | does |
|---|---|---|
| `ui_inspect` / `inspect_ui` | `{}` | view, open panel, window/image rects, active photo, selection, active mask, status; `copied` text |
| `ui_screenshot` / `screenshot` | `ui_screenshot {maxSize?, format?}`; `screenshot {maxSize?, format?, path?}` | window image; `screenshot` can save `path` (original/XMP refused) |
| `set_ui` | `{state}` | merge UI state, e.g. `{"view":"detail"}` (`photoGrid|squareGrid|detail|compare`) |
| `list_widgets` | `{filter?}` | widgets by automation id with rects `[x,y,w,h]` in screen points |
| `click` | `{widget? or x,y, count?, button?}` | click widget or screen point; `count:2` double click; `button:"left|right"` |
| `press_key` | `{key, ctrl?, cmd?, shift?, alt?}` | press key with modifiers (A–Z, 0–9, Enter, Escape, arrows, Space, Tab, F1…) |
| `type_text` | `{text}` | type into the focused field (click it first) |
| `clipboard` | `{action:"cut|copy|paste", text?}` | clipboard action in focused text field; `paste` uses `text` or system clipboard |
| `pointer_gesture` | `{events:[{kind:"down|drag|move|up", x, y}], shift?, cmd?, alt?}` | replay a real gesture on the photo in normalized 0..1 image coordinates: brush, gradient, crop handles, heal spots; Detail view needed |

**Live UI only works in connect mode.** A headless `--demo`/library server does not expose these tools, and `command_list` UI commands are absent unless the desktop app is connected. The wrapper `scripts/mcp-connect.py` starts the app with `--control 7980` and passes stdio to the CLI.

## `command_run` → 407 commands

Generated catalogues: `commands-edit.md` (210 edit headers) + `commands-rest.md` (197 rest items) = **407**; namespaces **42** (including `aiDefringe`). Not helpers: `mask.*`, `spot.*`, `crop.*`, `history.*`, `merge.*`, `develop.*`, `photo.*`, `library.*`, `print.*`, `slideshow.*`, `faces.*`, `denoise.*`, `segment.*`, `profile*`, `preset*`, `curve.*`, `pointColor.*`, `geometry.*`, `lens*`, `redeye.*`, `version.*`, `edit.*`, `aiDefringe.*`, etc.

## Connect / wrapper

`lightcraft-cli mcp --compact --connect 127.0.0.1:7980`; app `--control 7980`; library `%USERPROFILE%\Pictures\LightCraft Library`; wrapper `scripts/mcp-connect.py`, manual `scripts/start-lightcraft-app.ps1`. Do not run a second headless MCP on the same library (`catalog.lock`). If `lightcraft-cli` is not on `PATH`, set `LIGHTCRAFT_CLI`; the wrapper also checks `%LOCALAPPDATA%\Programs\ArtCraft\LightCraft` and `C:\Program Files\LightCraft`. `PYTHONUTF8=1`. `LIGHTCRAFT_*` env overrides.
