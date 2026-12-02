#!/usr/bin/env python3
"""Refresh the generated LightCraft skill references from the installed CLI.

Run after updating LightCraft:
    python scripts/refresh-reference.py

Regenerates: references/commands-edit.md, references/commands-rest.md,
references/controls.md, references/presets.md, references/manifest.json.
Hand-written files (SKILL.md, hdr.md, manual-editing.md, naming.md, ...) are left alone.

Options:
    --connect[=HOST:PORT]  query the RUNNING app (control port 7980). Default source.
    --demo                 use headless `lightcraft-cli run --demo` instead of --connect.
    --check                do not write; exit 1 if generated output would change (drift).
    --version-only         only print installed version + release check.

Env:
    LIGHTCRAFT_CLI           lightcraft-cli path
    LIGHTCRAFT_CONTROL       host:port (default 127.0.0.1:7980)
    LIGHTCRAFT_RELEASE_REPO  GitHub repo for release check (default storytold/lightcraft)
    PYTHONUTF8=1 / PYTHONIOENCODING=utf-8
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.request

os.environ.setdefault("PYTHONUTF8", "1")
os.environ.setdefault("PYTHONIOENCODING", "utf-8")

EXE = ".exe" if os.name == "nt" else ""

def _default_cli():
    if os.environ.get("LIGHTCRAFT_CLI"):
        return os.environ["LIGHTCRAFT_CLI"]
    found = shutil.which("lightcraft-cli" + EXE) or shutil.which("lightcraft-cli")
    if found:
        return found
    if os.name == "nt":
        base = os.environ.get("LOCALAPPDATA", os.path.join(os.environ.get("USERPROFILE", r"C:\Users\User"), "AppData", "Local"))
        return os.path.join(base, "Programs", "ArtCraft", "LightCraft", "lightcraft-cli.exe")
    if sys.platform == "darwin":
        return os.path.expanduser("~/Library/Application Support/ArtCraft/LightCraft/lightcraft-cli")
    return os.path.expanduser("~/.local/share/ArtCraft/LightCraft/lightcraft-cli")

CLI = _default_cli()
REF = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "references")
CONTROL = os.environ.get("LIGHTCRAFT_CONTROL", "127.0.0.1:7980")
RELEASE_REPO = os.environ.get("LIGHTCRAFT_RELEASE_REPO", "storytold/lightcraft")

EDIT_GROUPS = ["develop", "mask", "spot", "curve", "pointColor", "geometry", "lens",
               "lensBlur", "redeye", "profile", "profiles", "preset", "presets", "crop",
               "edit", "history", "version", "export", "merge", "denoise", "segment",
               "focus", "photo", "aiDefringe"]

# ---------- markdown escaping ----------
def esc(s):
    s = "" if s is None else str(s)
    s = s.replace("\r", " ").replace("\n", " ").replace("|", "\\|")
    return s

def esc_shortcut(s):
    s = "" if s is None else str(s)
    if s == "`":
        return "`` ` ``"
    return s.replace("`", "\\`")

def atomic_write(path, text):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    os.replace(tmp, path)

def write(name, text, check=False):
    path = os.path.join(REF, name)
    if check:
        old = ""
        try:
            with open(path, encoding="utf-8") as f:
                old = f.read()
        except OSError:
            old = ""
        if old != text:
            print("  DRIFT", name)
            return False
        print("  ok   ", name)
        return True
    atomic_write(path, text)
    print("  wrote", name, "(%d KB)" % (len(text.encode("utf-8")) // 1024))
    return True

def run(*args):
    p = subprocess.run([CLI, *args], capture_output=True, text=True,
                       encoding="utf-8", errors="replace",
                       env={**os.environ, "PYTHONUTF8": "1", "PYTHONIOENCODING": "utf-8"})
    if p.returncode != 0 and not p.stdout.strip():
        raise SystemExit("CLI failed: " + (p.stderr or " ").strip()[:500])
    return p.stdout

def source_args(mode):
    """Return args for `lightcraft-cli run`."""
    if mode == "connect":
        return ("run", "--connect=" + CONTROL)
    return ("run", "--demo")

def jsonlines(s):
    """Parse JSON-lines output, return last ok result."""
    rec = None
    for line in s.strip().splitlines():
        try:
            d = json.loads(line)
        except json.JSONDecodeError:
            continue
        if d.get("ok"):
            rec = d["result"]
    return rec

def query(mode, cmd, *args):
    return jsonlines(run(*source_args(mode), cmd, *args))

# ---------- commands + controls ----------
def commands_and_controls(mode, check=False):
    cmds = json.loads(run("commands", "--json"))
    ctrls = json.loads(run("controls", "--json"))
    vmatch = re.search(r"\d+\.\d+\.\d+", run("--version"))
    version = vmatch.group(0) if vmatch else "unknown"
    groups = {}
    for c in cmds:
        groups.setdefault(c["id"].split(".")[0], []).append(c)
    for v in groups.values():
        v.sort(key=lambda x: x["id"])

    out = ["# Команды редактирования LightCraft — полные параметры", "",
           "Сгенерировано из `lightcraft-cli commands --json` (%s)." % version,
           "Источник истины — `command_list`.", ""]
    for g in EDIT_GROUPS:
        if g not in groups:
            continue
        out += ["## " + g, ""]
        for c in groups[g]:
            out += ["### " + c["id"] + " — " + esc(c.get("label", ""))]
            if c.get("shortcut"):
                out.append("shortcut: " + esc_shortcut(c["shortcut"]))
            out.append(c.get("params", ""))
            if c["id"] == "photo.renamePreview" and "CAUTION" not in c.get("params", ""):
                out.append("**CAUTION:** generated text matches `photo.rename`; verify destructiveness before using on originals.")
            out.append("")
    ok = write("commands-edit.md", "\n".join(out), check)

    out = ["# Остальные команды LightCraft — каталог, метаданные, печать, слайдшоу", "",
           "Сгенерировано из `lightcraft-cli commands --json` (%s)." % version,
           "Полные описания параметров — `command_list`.", ""]
    for g in sorted(groups):
        if g in EDIT_GROUPS:
            continue
        out += ["## " + g, ""]
        for c in groups[g]:
            out += ["- **" + c["id"] + "** — " + esc(c.get("label", "")), "  " + c.get("params", "")]
        out.append("")
    ok = write("commands-rest.md", "\n".join(out), check) and ok

    by_sec = {}
    for c in ctrls:
        by_sec.setdefault(c["section"], []).append(c)
    out = ["# Слайдеры Develop: id, диапазон, шаг, значение по умолчанию", "",
           "Источник: `lightcraft-cli controls --json` (%s) и `list_controls`." % version,
           "Ставить значения: `set_develop {values: {\"light.exposure\": 0.4}}`.", ""]
    for sec in sorted(by_sec):
        out += ["## " + sec, "",
                "| id | label | min | max | default | step |",
                "|---|---|---|---|---|---|"]
        for c in sorted(by_sec[sec], key=lambda x: x["id"]):
            out.append("| `%s` | %s | %s | %s | %s | %s |" %
                       (c["id"], esc(c.get("label", "")), c.get("min"), c.get("max"), c.get("default"), c.get("step")))
        out.append("")
    ok = write("controls.md", "\n".join(out), check) and ok
    return version, len(cmds), len(ctrls), len(groups), ok

# ---------- presets ----------
def flat(prefix, value, out):
    if isinstance(value, dict):
        for k, v in value.items():
            flat((prefix + "." + k) if prefix else k, v, out)
    elif isinstance(value, list):
        out.append((prefix, json.dumps(value, ensure_ascii=False)))
    else:
        out.append((prefix, value))

def fmt(v):
    if isinstance(v, bool):
        return "true" if v else "false"
    if v is None:
        return "null"
    if isinstance(v, float) and v.is_integer():
        return str(int(v))
    return str(v)

CURVE_FALLBACK = [
    ("Linear", "[]", "[] (тождественная)"),
    ("Medium Contrast", "[[0,0],[0.25,0.2],[0.5,0.5],[0.75,0.8],[1,1]]", ""),
    ("Strong Contrast", "[[0,0],[0.25,0.14],[0.5,0.5],[0.75,0.86],[1,1]]", ""),
]
EXPORT_FALLBACK = [
    ("JPEG (Small)", '{"format":"jpeg","longEdge":2048,"quality":85,"colorSpace":"srgb"}'),
    ("JPEG (Large)", '{"format":"jpeg","longEdge":0,"quality":92,"colorSpace":"srgb"}'),
    ("Original + Settings", '{"format":"original"}'),
    ("DNG", '{"format":"dng"}'),
    ("Instagram Feed", '{"format":"jpeg","longEdge":1080,"quality":85,"colorSpace":"srgb","sharpen":"screen"}'),
    ("Instagram Story / Reel", '{"format":"jpeg","longEdge":1920,"quality":85,"colorSpace":"srgb","sharpen":"screen"}'),
    ("Web / Portfolio", '{"format":"jpeg","longEdge":2048,"quality":85,"colorSpace":"srgb","metadata":"copyright"}'),
    ("Full Resolution Master", '{"format":"jpeg","longEdge":0,"quality":95,"colorSpace":"displayP3"}'),
]

def presets(mode, check=False):
    rec = query(mode, "presets.list")
    if rec is None:
        raise SystemExit("could not list presets")
    ids = [p["id"] for p in rec]
    dest = os.path.join(tempfile.gettempdir(), "lightcraft-presets.lcpreset").replace("\\", "/")
    run(*source_args(mode), "preset.export", "path=" + dest, "ids=" + json.dumps(ids, separators=(",", ":")))
    with open(dest, encoding="utf-8") as f:
        data = json.load(f)

    out = ["# Пресеты LightCraft: что внутри каждого", "",
           "Сгенерировано через `preset.export`, `curve.presets`, `export.presets` из установленной версии LightCraft.",
           "Ключи — пути в `develop` JSON (`snake_case`), значения — те же числа, что у слайдеров.", "",
           "## Как этим пользоваться агенту", "",
           "- Пресет — это **рецепт**, а не кнопка. По умолчанию агент ставит те же числа руками",
           "  (`set_develop {values|settings}`), чтобы контролировать каждый шаг. Именование — `references/naming.md`.",
           "- `preset.apply {id, amount}` — только по явной просьбе, и затем довести руками.",
           "- Свои пресеты: `preset.create`, `preset.update`, `preset.saveRecipe`.", "",
           "## Встроенные develop-пресеты (%d)" % len(data["presets"]), ""]
    groups = {}
    for p in data["presets"]:
        groups.setdefault(p.get("group") or "—", []).append(p)
    for g in sorted(groups):
        out += ["## " + g, ""]
        for p in sorted(groups[g], key=lambda x: x["name"]):
            out.append("### " + p["name"] + " — `" + p["id"] + "`")
            pairs = []
            flat("", p["settings"], pairs)
            out += ["- `" + k + "` = " + fmt(v) for k, v in pairs]
            out.append("")

    # Point curve presets: query, fallback to built-ins
    curve_rows = []
    try:
        cp = query(mode, "curve.presets") or {}
        for p in cp.get("presets", []):
            master = json.dumps(p.get("master", []), separators=(",", ":"))
            curve_rows.append((p.get("name", ""), master, ""))
    except Exception:
        curve_rows = []
    if not curve_rows:
        curve_rows = CURVE_FALLBACK
    out += ["## Point curve пресеты (%d, `curve.presets`)" % len(curve_rows), "",
            "| name | master |", "|---|---|"]
    for name, master, note in curve_rows:
        cell = master + ((" " + note) if note else "")
        out.append("| " + esc(name) + " | " + esc(cell) + " |")
    out += ["", "`curve.applyPreset {name}` или руками `develop.curve {channel, points}`.",
            "Параметрическая кривая (`curve.highlights/lights/darks/shadows`) — отдельно.", ""]

    # Export presets: query, fallback
    export_rows = []
    try:
        ep = query(mode, "export.presets") or []
        if isinstance(ep, dict):
            ep = ep.get("presets", [])
        for p in ep:
            export_rows.append((p.get("name", ""), json.dumps(p.get("params", {}), separators=(",", ":"), ensure_ascii=False)))
    except Exception:
        export_rows = []
    if not export_rows:
        export_rows = EXPORT_FALLBACK
    out += ["## Export-пресеты (%d, `export.presets`)" % len(export_rows), "",
            "| name | params |", "|---|---|"]
    out += ["| " + esc(n) + " | `" + esc(v) + "` |" for n, v in export_rows]
    out += ["", "`export {preset: \"Instagram Feed\", ...}` — поля можно переопределить.", ""]
    return write("presets.md", "\n".join(out), check)

def manifest(version, ncmds, nctrls, ngroups, check=False):
    generated_at = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    if check:
        try:
            with open(os.path.join(REF, "manifest.json"), encoding="utf-8") as f:
                old = json.load(f)
            generated_at = old.get("generated_at", generated_at)
        except (OSError, json.JSONDecodeError):
            pass
    data = {
        "lightcraft_version": version,
        "generated_at": generated_at,
        "source": "lightcraft-cli commands --json / controls --json / preset.export / curve.presets / export.presets / mcp tools/list",
        "counts": {"commands": ncmds, "sliders": nctrls, "namespaces": ngroups,
                   "presets_builtin": 41, "preset_groups": 10, "curve_presets": 3,
                   "export_presets": 8, "mask_families": 10,
                   "helpers_headless": 17, "helpers_connect": 28,
                   "references": 15, "examples": 7},
        "files": ["commands-edit.md", "commands-rest.md", "controls.md", "presets.md",
                  "develop-json.md", "masks-spots.md", "hdr.md", "manual-editing.md",
                  "export.md", "library.md", "addons.md", "naming.md", "traps.md",
                  "mcp-tools.md", "manifest.json"],
        "naming": "values=slider-id(camelCase); settings=nested snake_case; commands=camelCase; see naming.md",
        "note": "Headless --compact tools/list = 17; connect adds 11 live-UI entries (28 total). AI Defringe commands exist, but no .onnx model is installed; optics.aiDefringe is in controls but develop.get in the 0.22.0 demo does not show it — check aiDefringe.status.",
    }
    return write("manifest.json", json.dumps(data, ensure_ascii=False, indent=2) + "\n", check)

def version_check(version):
    repo = RELEASE_REPO
    try:
        req = urllib.request.Request(
            "https://api.github.com/repos/%s/releases/latest" % repo,
            headers={"User-Agent": "lightcraft-manual-skill", "Accept": "application/vnd.github+json"})
        with urllib.request.urlopen(req, timeout=10) as r:
            latest = json.load(r)["tag_name"].lstrip("v")
        print("installed:", version, "| latest release:", latest,
              "| up to date" if latest == version else "| UPDATE AVAILABLE")
        return latest == version
    except Exception as e:
        print("version check skipped:", e)
        return None

def main():
    args = sys.argv[1:]
    check = "--check" in args
    mode = "demo" if "--demo" in args else "connect"
    for a in args:
        if a.startswith("--connect="):
            globals()["CONTROL"] = a.split("=", 1)[1]
    if "--version-only" in args:
        vmatch = re.search(r"\d+\.\d+\.\d+", run("--version"))
        v = vmatch.group(0) if vmatch else "unknown"
        version_check(v)
        return
    print("Refreshing LightCraft references from", CLI, "mode=" + mode, "check=" + str(check))
    version, ncmds, nctrls, ngroups, ok = commands_and_controls(mode, check)
    ok = presets(mode, check) and ok
    ok = manifest(version, ncmds, nctrls, ngroups, check) and ok
    up = version_check(version)
    if check and not ok:
        print("DRIFT detected; run without --check to regenerate")
        sys.exit(1)
    print("done")

if __name__ == "__main__":
    main()
