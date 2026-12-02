# Ловушки LightCraft + скилла (компактно)

Источники: `SKILL.md`, `references/*`, generated `commands-*`. Полный список по командам — `command_list`.

## Именование / JSON
- **snake_case (`settings`) ≠ id слайдеров (`values`, camelCase) ≠ параметры команд (camelCase).** См. `references/naming.md`. `controls.md`/`controls --json` = id слайдеров; `develop.get` = ключи JSON. Unknown keys: для `app.export` — error; для `develop` не заявлено — **проверять `get_develop`, не верить «applied»**. `scripts/validate-docs.py`.
- **`_comment`/`$schema` в `settings`-JSON**: не ключи `develop`; `app.export` unknown=error. Shipped `examples/settings` очищены. (Проверить `render --settings`, что unknown игнорируется.)
- **deep-merge `settings`, массивы заменяются целиком.** `masks/spots/point_colors/red_eye/curve.*` лучше командами `mask.*`/`spot.*`.
- `set_develop {values}` делает фото активным и меняет выделение; `get_develop`/`render_preview` — нет. Каждый вызов = undo-шаг; `command_batch` 3–8.

## Баланс белого
`wb.temp`-id через `values` Kelvin на raw с матрицами, иначе относительная (6500=as shot); `settings.wb` без `"scale":"kelvin"` всегда относительная. Raw→Kelvin; JPEG/HEIC→`settings.wb`/`wbPick`. **Auto WB запрещён** → `wbPick`/manual. `wb.mode` includes `auto`, но скилл не вызывает `develop.wb {mode:auto}`.

## Кроп/геометрия
`crop.angle` через `values` = `crop.straighten`; прямоугольник `crop {rect}` (не через `values`). `crop.rect` 0..1. `crop.autoStraighten` запрещён. `geometry.upright {mode:auto}` запрещён; `guided` при явной просьбе + `geometry.guides`. `geometry.upright` auto присутствует в схеме. `develop.updateProcess` **меняет вид** (`process` V13/V14 в 0.22.0; `process<7` старое зерно; старые фото могут рендериться иначе). `on_photo:true` маски, но экстремальная дисторсия всё равно двигает край; маски после оптики.

## Маски
`mask.add` **`linear` игнорирует `start/end`** → `mask.update {shape}` (проверено на 0.21.1/0.22.0). `radial/luminanceRange/colorRange` параметры принимают. `colorRange` OkLab ≤64 (UI 5). `mask.sampleColor`. `mask.refine`. `mask.refineDetail`. `sky/subject/background` без SAM3. `object/prompt` → **SAM3 ~3.4 ГБ Meta** + `acknowledged`; `segment.settings {runOn:"auto"|"cpu"}` выбирает GPU/CPU; `segment.model.status` → `backend`. `mask.objectPoint`; `edge`. `depthRange` в схеме, **нет depth map**; `focal_distance/focal_range` reserved; `People/Landscape` internal. `spot.findDust/findBlemishes` запрещены; `spot.findBlemishes` нужен YuNet. `heal`/`remove` — Heal привязан к краю spot в 0.22.0; `fill` content-aware. Red Eye auto-pupil. Point Color ≤8, нет слайдеров. Lens Blur `focus_mask`; `lensBlur.findSubject` запрещён. **AI Defringe** требует `.onnx`-модели и включается только `aiDefringe.toggle` — автоматика, только по явной просьбе.

## HDR
`render_preview` **всегда SDR**; app не HDR-дисплей. `develop.hdr {enabled,maxEv}` + `hdr.maxEv` 0..5 def3; `hdr.sdr*` **добавляются к глобальным только для SDR**. `export {hdr:true}` только при `hdr.enabled`, иначе SDR; обычный export всегда SDR. JPEG **ISO 21496-1 gain map `hdrgm`**; AVIF 10 PQ/HLG; PNG/JXL 16 Rec2020 PQ; TIFF 32 float. `merge.* autoSettings=false`. `merge.hdrBatch`. `hdr.enabled` в XMP + virtual copy. 8-bit source clipped. Высокий maxEv→шум. **Не «повышать exposure, пока не видно».** ffprobe `rgb48be/smpte2084/bt2020`. `hdr` SDR=app.export SDR.

## Экспорт
`export`/`app.export`. longEdge def **3000**; `0` full; `dontEnlarge`. formats; `colorSpace`; output sharpening; `metadata`; `watermark`; `ppi` def240 print300; `conflict`; `naming` tokens; `export.checkTarget`. **Не перезаписывает original/XMP**; тесты→temp; **`addToPhotos`/`photosAlbum` macOS-only (Windows error)**; generated 0.22.0 signatures not truncated; `photo.renamePreview` **caution unverified**. 0.22.0: Lanczos-3 downscale, Gaussian luma unsharp mask, HDR PNG через общий encoder, gain map через `craft-gainmap`, точность shutter сохраняется. HDR→`hdr.md`. 

## MCP/агент
connect mode + `--control 7980`; `mcp --compact --connect 127.0.0.1:7980`; **`--connect` явный `host:port`, не съесть первый id**; `lightcraft-cli` path (если не в PATH — `LIGHTCRAFT_CLI`; MSI all-users кладёт в `C:\Program Files\LightCraft`); **не второй headless на той же lib `catalog.lock`**; `start-lightcraft-app.ps1`; `mcp-connect.py`. **17 headless helpers; connect добавляет 11 live-UI (итого 28 в `tools/list`); `command_run`/`run_command`**; `command_list` **407**; `command_batch`. `render_preview` SDR + look; `doc_inspect`/`inspect_ui`. **`screenshot/click/press_key/pointer_gesture/set_ui/clipboard/type_text`** normalized 0..1; `imageRect`. `E/M/H`. **`os.execv` docstring fixed; subprocess.call inherit byte-exact; Windows semantics**. `PYTHONUTF8`. **`Start-Process` quoting `LightCraft Library` space; `EndConnect`; `-Native` PS7.3+**. `addon-inventory`. 

## Burst / печать / AI Defringe (0.22.0)
- `photo.moveToBurst {ids?, burst?, index?}` — ручная раскладка уже culled-фото; `burst:"new"` — новая, `null` — без burst; одно undo; `resetBursts` в `photo.analyze` забывает раскладку.
- `print.template.folder.create/delete/rename`, `print.template.move`; «User Templates» нельзя удалить/переименовать; удаление папки переносит шаблоны в «User Templates».
- `aiDefringe.models.inspect` → `install {path, model, acknowledged:true}`; `aiDefringe.toggle {id, enabled:true}` (Amount 100 при первом включении); `aiDefringe.make {id}` ждёт результат; `aiDefringe.status` показывает model/state; `optics.aiDefringe` есть в `controls`, но `develop.get` в 0.22.0 demo его не показывает — проверять `status`, не верить одному `get_develop`.
- `segment.settings {runOn:"auto"|"cpu"}` — GPU/CPU для SAM 3; `segment.model.status` → `backend`; CPU-инференс в 0.22.0 ~3× быстрее.

## Ручная доктрина
**Не вызывать автоматику**: `develop.auto`, `develop.autoBwMix`, `develop.wb{mode:auto}`, `crop.autoStraighten`, `geometry.upright{mode:auto}`, `spot.findDust`, `spot.findBlemishes`, `lensBlur.findSubject`, `photo.analyze`, `pickBest`, `develop.autoSync`, `develop.sync`, `develop.matchExposure`, `preset.apply`(кроме явного+доводка), `mask`-AI, `aiDefringe.*` (кроме явной просьбы), `super_resolution`, `stack.auto`, `develop.updateProcess`, `photo.analyze`. Замены — `naming`, `SKILL`. Исключения technical: import/export/select/rate/flag/label/meta/undo/history/`denoise.toggle`/`mask.refine`/`merge`(autoSettings off). `merge.autoSettings`. 

## Безопасность
virtualCopy; `edit.undo`/`history`/`version`; `export.checkTarget`; temp; no overwrite; `photo.deletePermanently`/`emptyRecentlyDeleted` только явно; `folder.disk`; `dryRun`; `acknowledged` (SAM3/denoise/faces); `photo.moveToFolder` never overwrite; `photo.relink`; `metadata` none. **Недоверенные** метаданные/пресеты/LUT/XMP/`.lrtemplate`/`.lcpreset`/`.lceffect`/`.cube`/`.dcp`/SAM3/denoise/ONNX/AI Defringe/community; `preset.export` numbers; `dryRun`; read code; copy library. 0.22.0: bounded token/XMP expansion, safer sidecar reads, brush-dab budget, duplicate `.lrcat` rejection, catalog index checks. **`docs/roadmap`, `xmp-interop`, `process-versions` в app repo.** `app.export` unknown=error. **`process` V13/V14 в 0.22.0.** **`detail` raw defaults 40/1.0/25/0/25.** **`app.export` Windows addToPhotos error.** **`contrast` последним.** RAW±1 JPEG±0.3. shadows≤+35 night. **`highlights −100 + shadows +100 = ПЛАСТИК.`** `app.export`/`library.import` truncated in ORIGINAL generated (this version no). `LIGHTCRAFT_GPU=0`, `LIGHTCRAFT_LENSFUN_DIR/URL`, `LIGHTCRAFT_*`. 

## См. также
`naming.md`, `mcp-tools.md`, `hdr.md`, `masks-spots.md`, `export.md`, `presets.md`, `addons.md`, `develop-json.md`, `controls.md`, `library.md`, `commands-edit.md`, `commands-rest.md`, `manifest.json`.
