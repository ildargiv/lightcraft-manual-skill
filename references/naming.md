# Именование параметров LightCraft (3 системы — не смешивать)

LightCraft одновременно использует **три** системы имён. Источник истины — `lightcraft-cli controls --json` / `list_controls` + `develop.get`, но карта ниже покрывает все примеры этого скилла. Автоматическая проверка — `scripts/validate-docs.py`.

## 1. `set_develop {values}` / `develop.set` — плоские id слайдеров (`camelCase`)

id из `references/controls.md`; форма `section.control`; `camelCase` внутри секции:

`light.exposure`, `light.contrast`, `light.highlights`, `light.shadows`, `light.whites`, `light.blacks`,
`detail.sharpenAmount`, `detail.sharpenRadius`, `detail.sharpenDetail`, `detail.sharpenMasking`, `detail.nrLuminance`, `detail.nrDetail`, `detail.nrContrast`, `detail.nrColor`, `detail.nrColorDetail`, `detail.nrColorSmoothness`, `enhance.denoise`,
`hdr.maxEv`, `hdr.sdrBrightness`, `hdr.sdrContrast`, `hdr.sdrHighlights`, `hdr.sdrShadows`, `hdr.sdrWhites`, `hdr.sdrClarity`,
`wb.temp`, `wb.tint`, `color.saturation`, `color.vibrance`,
`mixer.<band>.hue`, `mixer.<band>.sat`, `mixer.<band>.lum` (band ∈ red/orange/yellow/green/aqua/blue/purple/magenta),
`bw.<band>`, `calibration.redHue`, `calibration.redSat`, `calibration.greenHue`, `calibration.greenSat`, `calibration.blueHue`, `calibration.blueSat`, `calibration.shadowsTint`,
`curve.highlights`, `curve.lights`, `curve.darks`, `curve.shadows`, `curve.splitHighlights`, `curve.splitMid`, `curve.splitShadows`, `curve.refineSaturation`,
`grading.balance`, `grading.blending`, `grading.global.hue`, `grading.shadows.hue`, `grading.shadows.sat`, `grading.shadows.lum`, `grading.midtones.*`, `grading.highlights.*`, `grading.global.*`,
`effects.texture`, `effects.clarity`, `effects.dehaze`,
`optics.caRed`, `optics.caBlue`, `optics.distortion`, `optics.vignetting`, `optics.vignettingMidpoint`, `optics.profileDistortion`, `optics.profileVignetting`, `optics.defringePurple`, `optics.defringeGreen`, `optics.defringePurpleHueLo`, `optics.defringePurpleHueHi`, `optics.defringeGreenHueLo`, `optics.defringeGreenHueHi`, `profile.amount`,
`geometry.horizontal`, `geometry.vertical`, `geometry.rotate`, `geometry.scale`, `geometry.offsetX`, `geometry.offsetY`, `geometry.aspect`, `crop.angle`,
`grain.amount`, `grain.size`, `grain.roughness`, `vignette.amount`, `vignette.feather`, `vignette.midpoint`, `vignette.roundness`, `vignette.highlights`, `lensBlur.amount`, `lensBlur.boost`, `lensBlur.transition`.

## 2. `set_develop {settings}` / `develop.merge` — вложенный `develop` JSON (`snake_case`)

Deep-merge; **массивы заменяются целиком** (`masks`, `spots`, `point_colors`, `red_eye`, `curve.master/red/green/blue`). Ключи `snake_case`; `develop.get` показывает реальные ключи. `controls.md`/`controls --json` даёт **id слайдеров**, не JSON-ключи.

### топ-уровень
`process`, `version`, `treatment`, `profile`, `orientation`, `disabled_sections`, `wb`, `light`, `curve`, `color`, `mixer`, `bw_mix`, `calibration`, `grading`, `effects`, `detail`, `enhance`, `optics`, `geometry`, `crop`, `vignette`, `grain`, `lens_blur`, `hdr`, `masks`, `spots`, `point_colors`, `red_eye`.

### `detail` (JSON snake_case ↔ id слайдера)
| settings key | values id |
|---|---|
| `sharpen_amount` | `detail.sharpenAmount` |
| `sharpen_radius` | `detail.sharpenRadius` |
| `sharpen_detail` | `detail.sharpenDetail` |
| `sharpen_masking` | `detail.sharpenMasking` |
| `nr_luminance` | `detail.nrLuminance` |
| `nr_detail` | `detail.nrDetail` |
| `nr_contrast` | `detail.nrContrast` |
| `nr_color` | `detail.nrColor` |
| `nr_color_detail` | `detail.nrColorDetail` |
| `nr_color_smoothness` | `detail.nrColorSmoothness` |
| `nr_outliers` | — (bool, не слайдер) |
| `denoise` (в `enhance`) | `enhance.denoise` |

### `wb`
`mode`, `temp`, `tint`, `scale`. `scale:"kelvin"` → абсолютный K; иначе относительная (6500=как снято). `wb.temp`-id через `values` сам выбирает шкалу по файлу; `settings.wb` без `scale` всегда относительная.

### `hdr`
| settings key | values id / command |
|---|---|
| `enabled` | `develop.hdr {enabled}` |
| `max_ev` | `hdr.maxEv` / `develop.hdr {maxEv}` |
| `sdr_brightness` | `hdr.sdrBrightness` |
| `sdr_contrast` | `hdr.sdrContrast` |
| `sdr_highlights` | `hdr.sdrHighlights` |
| `sdr_shadows` | `hdr.sdrShadows` |
| `sdr_whites` | `hdr.sdrWhites` |
| `sdr_clarity` | `hdr.sdrClarity` |

### `calibration`
`red_hue`, `red_sat`, `green_hue`, `green_sat`, `blue_hue`, `blue_sat`, `shadows_tint` ↔ id `calibration.redHue`, …, `calibration.shadowsTint`.

### `grading`
`balance`, `blending`, `global`, `shadows`, `midtones`, `highlights` `{hue,lum,sat}`.

### `geometry` / `crop`
`upright`, `guides`, `horizontal`, `vertical`, `rotate`, `scale`, `offset_x`, `offset_y`, `aspect`, `constrain_crop`, `upright_transform`; `crop {aspect,flip_h,flip_v,geometry{angle,rect}}`, `rect` 0..1.

### `lens_blur`
`enabled`, `amount`, `boost`, `transition`, `focus_mask`, `shape`, `focus_strokes`, `blur_strokes`; `focal_distance`/`focal_range` **reserved, not rendered**.

### маски
`on_photo`, `refine`, `components`, `adjust` `{...,temp,tint,color_hue,color_sat,amount,lens_blur,lens_blur_off,lens_blur_outside,lens_blur_boost,lens_blur_transition,sharpness,noise,moire,defringe,hue,saturation,...}`; `auto_mask`, `source_offset`, `pupil_size`, `flip_*`; colorRange samples OkLab.

### `vignette` / `grain`
`amount,feather,midpoint,roundness,highlights,style` / `amount,size,roughness,seed`.

## 3. Команды `develop.*`, `mask.*`, `spot.*`, `crop.*`, `merge.*`, `app.export`, `photo.*`, UI — `camelCase` параметры команд (отдельно от JSON-ключей)

`maxEv`, `autoSettings`, `hdrTransfer`, `bitDepth`, `dngCompression`, `tiffCompression`, `longEdge`, `shortEdge`, `dontEnlarge`, `longEdge`, `quality`, `colorSpace`, `metadata`, `removeLocation`, `watermark`, `addToPhotos`, `photosAlbum`, `destinationMode`, `startNumber`, `conflict`, `subfolder`, `naming`, `ppi`, `sharpen`, `sharpenAmount`, `jxlLossless`, `jxlEffort`, `jxlProgressive`, `limitKb`, `preset`,
`autoMask`, `connect`, `pressure`, `erase`, `density`, `flow`, `feather`, `size`, `moveSource`, `pupilSize`, `catchlight`, `pet`, `darken`, `sampleColor`, `objectPoint`, `refineDetail`, `addComponent`, `toolEffect`, `lensBlur*`, `keepRatio`, `autoCrop`, `boundaryWarp`, `maxMegapixels`, `deghost`, `align`, `stack`, `preview`, `previewPath`, `bracket`, `projection`, `fillEdges`, `hdr` (`export {hdr:true}`), `hdrTransfer`, `format`, `dng`, `recipe`, `metadataPreset`, `organize`, `mode`, `destination`, `album`, `rename`, `renameStart`, `dryRun`, `local`, `merged`, `apply`, `score`, `nmsIou`, `maxFaces`, `acknowledged`, `activate`, `background`, `retry`, `scope`, `runOn`, `cacheGb`, `threads`, `cpuOnly`, `budgetMs`.

## Наблюдаемые расхождения оригинала (исправлены в этой версии)
- `develop-json.md` пример partial-merge использовал camelCase `detail`, под правилом snake_case → **`snake_case`**.
- `manual-editing.md` §0 `detail` camelCase → **snake_case**; `optics` snake_case.
- `hdr.md`/`SKILL.md` `maxEv`↔`max_ev`, `hdr.sdrBrightness`↔`sdr_brightness` — разделено выше.
- `calibration.shadowsTint`↔`shadows_tint`.
- `mask.brushStroke {autoMask}`↔JSON `auto_mask`; `spot` `moveSource`↔`source_offset`; `redeye {pupilSize}`↔`pupil_size`.
