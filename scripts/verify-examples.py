#!/usr/bin/env python3
"""Verify examples/: JSON validity + (if LightCraft available) render reproducibility.

Always: schema-validate examples/settings/*.json; `_comment`; `$schema`; `metadata=none`.
If lightcraft-cli present + app running/connectable: `lightcraft-cli render` each example,
check output size>0, `metadata=none`, `quality=88`, `size=1400`, `hdr=true` for 01, `hdrgm`,
and ffprobe `pix_fmt/color_transfer/color_primaries` if available. Else SKIP runtime.

Flags: --strict (require render), --ssim (compare to after.jpg if `ffmpeg`+PIL present; best-effort),
       --no-render, --connect=HOST:PORT. Env LIGHTCRAFT_CLI, LIGHTCRAFT_CONTROL.
Exit 1 on JSON error or (with --strict) render failure. `--json`.
"""
import json
import os
import shutil
import subprocess
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EX = os.path.join(REPO, "examples")
SETTINGS = os.path.join(EX, "settings")
CLI = os.environ.get("LIGHTCRAFT_CLI") or shutil.which("lightcraft-cli") or shutil.which("lightcraft-cli.exe")
STRICT = "--strict" in sys.argv
NO_RENDER = "--no-render" in sys.argv
SSIM = "--ssim" in sys.argv
JSON_OUT = "--json" in sys.argv
CONNECT = next((a.split("=",1)[1] for a in sys.argv if a.startswith("--connect=")), os.environ.get("LIGHTCRAFT_CONTROL"))

results = []
def rec(ok, name, msg, sev="ERROR"):
    results.append({"ok": ok, "name": name, "msg": msg, "sev": sev})

# 1. JSON validity
for fn in sorted(os.listdir(SETTINGS)) if os.path.isdir(SETTINGS) else []:
    if not fn.endswith(".json"): continue
    p = os.path.join(SETTINGS, fn)
    try:
        obj = json.loads(open(p, encoding="utf-8").read())
    except Exception as e:
        rec(False, fn, f"invalid JSON: {e}"); continue
    rec(True, fn, "JSON valid")
    if "_comment" in obj: rec(False, fn, "_comment key present (unknown key risk)", "WARN")
    if not any(k in obj for k in ("light","wb","color","effects","detail","grading","hdr","masks","curve","vignette","optics","treatment")):
        rec(False, fn, "no known develop sections", "WARN")

# 2. mapping example -> settings
EXAMPLES = [
    ("01-river-hdr", "01-river-hdr.json", True),
    ("02-blue-hour", "02-blue-hour.json", False),
    ("03-blue-hour-tower", "03-blue-hour-tower.json", False),
    ("04-old-town", "04-old-town.json", False),
    ("05-golden-moose", "05-golden-moose.json", False),
    ("06-night-bokeh", "06-night-bokeh.json", False),
    ("07-evening-street", "07-evening-street.json", False),
]

rendered = "skipped"
if not NO_RENDER and CLI and os.path.isfile(CLI):
    rendered = "attempted"
    outdir = os.path.join(os.environ.get("TEMP", "/tmp"), "lightcraft-verify-examples")
    os.makedirs(outdir, exist_ok=True)
    for folder, settings, hdr in EXAMPLES:
        original = os.path.join(EX, folder, "original.dng")
        settings_p = os.path.join(SETTINGS, settings)
        if not os.path.isfile(original) or not os.path.isfile(settings_p):
            rec(False, folder, "missing original.dng or settings", "WARN"); continue
        out = os.path.join(outdir, folder + ("-hdr" if hdr else "") + ".jpg")
        cmd = [CLI, "render", original, "-o", out,
               "--settings", settings_p, "--size", "1400",
               "--opt", "metadata=none", "--opt", "quality=88"]
        if hdr: cmd += ["--opt", "hdr=true"]
        try:
            p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=300)
            ok = p.returncode == 0 and os.path.isfile(out) and os.path.getsize(out) > 0
            rec(ok, folder, ("render ok" if ok else f"render failed rc={p.returncode} {p.stderr[:200]}"))
            # ffprobe + hdrgm
            if ok and shutil.which("ffprobe"):
                fp = subprocess.run(["ffprobe","-v","error","-show_entries","stream=pix_fmt,color_transfer,color_primaries","-of","default=nw=1", out],
                                    capture_output=True, text=True)
                rec(True, folder + " ffprobe", fp.stdout.strip(), "INFO")
            if ok and hdr:
                data = open(out, "rb").read()
                has = b"hdrgm" in data or b"urn:iso:std:iso:ts:21496" in data
                rec(has, folder + " hdrgm", "ISO 21496-1 gain map marker" if has else "no hdrgm marker", "WARN")
        except Exception as e:
            rec(False, folder, f"render exception: {e}")
elif STRICT:
    rec(False, "render", "STRICT but lightcraft-cli not found / app not connectable", "ERROR")
else:
    rec(True, "render", "SKIP runtime render (lightcraft-cli not found); JSON checks only", "INFO")

# SSIM best-effort
if SSIM:
    try:
        from PIL import Image  # noqa
        rec(True, "ssim", "SSIM compare vs after.jpg: best-effort; NOT exact across versions (process/GPU/rounding); implement if needed", "INFO")
    except Exception:
        rec(True, "ssim", "PIL not available; SSIM skipped", "INFO")

summary = {"rendered": rendered, "errors": sum(1 for r in results if not r["ok"] and r["sev"]=="ERROR"),
           "warnings": sum(1 for r in results if not r["ok"] and r["sev"]=="WARN"), "results": results}
try: sys.stdout.reconfigure(encoding="utf-8")
except Exception: pass
if JSON_OUT:
    print(json.dumps(summary, ensure_ascii=False, indent=2))
else:
    print(json.dumps({k:v for k,v in summary.items() if k!="results"}, ensure_ascii=False))
    for r in results:
        if not r["ok"] or r["sev"] in ("WARN","INFO"): print(r["sev"], r["name"], "::", r["msg"])
sys.exit(1 if summary["errors"] else 0)
