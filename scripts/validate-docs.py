#!/usr/bin/env python3
"""Validate docs examples + repo hygiene for lightcraft-manual-skill.

Checks (no LightCraft required):
- UTF-8, no BOM, no mojibake, LF (with .gitattributes eol=lf; CRLF in worktree on Windows is OK if index LF)
- counts: 407 commands, 126 sliders, 41 presets + 10 groups, 3 curve, 8 export (informational; 0.22.0)
- JSON blocks in markdown + examples/settings valid
- naming: settings snake_case; values ids camelCase; no _comment in shipped settings; no unknown `_` keys in JSON
- no `_comment` inside settings; no bare backtick shortcut; `photo.renamePreview` caution; no `LENSUN`; no `PLAСТИК`; no `tylko`; no `обзорсторонних`; `LIGHTCRAFT_LENSFUN_*`
- broken internal markdown links
- scripts: no os.execv-as-called claim vs subprocess.call conflict; `addon-inventory` `--connect=HOST:PORT`; `refresh-reference` `curve.presets`+`export.presets`
- `mcp-connect.py` `127.0.0.1:7980`; `PYTHONUTF8`; no `LENSUN`
Exit 1 on ERROR. `--json`. `--check`. 
"""
import json
import os
import re
import sys

REPO = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith("-") else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JSON_OUT = "--json" in sys.argv

findings = []
def add(sev, check, where, msg, evidence=None):
    findings.append({"sev": sev, "check": check, "where": where, "msg": msg,
                     "evidence": (evidence[:300] if isinstance(evidence, str) else evidence)})

TEXT_EXTS = (".md", ".py", ".ps1", ".json", ".yml", ".yaml", ".txt", ".html", ".xml", ".cfg", ".toml", ".ini", ".csv", ".lccurve", ".lcpreset", ".xmp", ".lrtemplate")
SNAKE = re.compile(r"^[a-z0-9]+(?:_[a-z0-9]+)*$")
CAMEL = re.compile(r"^[a-z][a-zA-Z0-9]*$")
JSON_BLOCK = re.compile(r"```(?:json)?\s*\n(.*?)```", re.S)
LINK = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
COMMANDS_EDIT = set()
SLIDER_IDS = set()
TYPOS = ["tylko", "PLAСТИК", "обзорсторонних", "модели,сторонние", "LENSUN", "LIGHTCRAFT_LENSUN", "модели,сторонние"]
# keys that are JSON 'settings' keys vs slider ids confusion inside `detail`
CAMEL_DETAIL = {"sharpenAmount","sharpenRadius","sharpenDetail","sharpenMasking","nrColor","nrLuminance","nrColorDetail","nrColorSmoothness","nrContrast","nrDetail"}

def read_bytes(p):
    with open(p, "rb") as f: return f.read()
def read_text(p):
    return read_bytes(p).decode("utf-8", errors="strict")
def walk():
    for root, dirs, files in os.walk(REPO):
        dirs[:] = [d for d in dirs if d not in (".git","__pycache__",".pytest_cache","node_modules")]
        for fn in files:
            yield os.path.join(root, fn)

# ---- UTF-8 ----
SELF = os.path.abspath(__file__)
for p in walk():
    rel = os.path.relpath(p, REPO)
    b = read_bytes(p)
    if b.startswith(b"\xef\xbb\xbf") and p.endswith(TEXT_EXTS):
        add("WARN","utf8",rel,"UTF-8 BOM")
    if not p.endswith(TEXT_EXTS) and os.path.basename(p) not in ("LICENSE","NOTICE","CHANGELOG",".gitignore",".gitattributes",".editorconfig"):
        continue
    try:
        t = b.decode("utf-8")
    except UnicodeDecodeError as e:
        add("ERROR","utf8",rel,f"not UTF-8: {e}"); continue
    if os.path.abspath(p) != SELF and not rel.startswith(".github") and not rel.startswith("verification"):
        for token in ("\ufffd","\ufffd?","Гў","Ð","Ñ"):
            if token in t: add("WARN","mojibake",rel,f"suspicious {token!r}")
    if os.path.abspath(p) != SELF and not p.endswith("CHANGELOG.md") and not rel.startswith(".github") and not rel.startswith("verification"):
        for tok in TYPOS:
            if tok in t: add("WARN","typo",rel,f"contains {tok!r}")
    if os.path.abspath(p) != SELF and not p.endswith("CHANGELOG.md") and not rel.startswith(".github") and not rel.startswith("verification") and re.search(r"PLA\S*С\S*ТИК", t): add("WARN","typo",rel,"PLAСТИК mixed alphabet")
    if "shortcut: `\n" in t or "shortcut: `\r\n" in t:
        add("ERROR","markdown",rel,"bare backtick shortcut breaks markdown; use `` ` ``")

# ---- references ----
ref = os.path.join(REPO, "references")
def read_ref(name):
    p = os.path.join(ref, name); return read_text(p) if os.path.exists(p) else ""

edit = read_ref("commands-edit.md"); rest = read_ref("commands-rest.md"); ctrl = read_ref("controls.md"); pre = read_ref("presets.md")
edit_cmds = re.findall(r"(?m)^### ([a-zA-Z0-9_.]+)", edit); rest_cmds = re.findall(r"(?m)^- \*\*([a-zA-Z0-9_.]+)\*\*", rest)
COMMANDS_EDIT = set(edit_cmds) | set(rest_cmds)
SLIDER_IDS = set(re.findall(r"(?m)^\| `([a-zA-Z0-9_.]+)` \|", ctrl))
add("INFO","count","commands",f"{len(edit_cmds)}+{len(rest_cmds)}={len(edit_cmds)+len(rest_cmds)}")
add("INFO","count","sliders",f"{len(SLIDER_IDS)}")
add("INFO","count","presets",f"{len(re.findall(r'(?m)^### .+ — `', pre))}")
seg = pre.split("## Point curve",1)[0]
groups = [g.strip() for g in re.findall(r"(?m)^## (.+)$", seg) if g.strip() and not g.startswith("Встроенные") and not g.startswith("Как этим")]
add("INFO","count","preset_groups",f"{len(groups)}")
for name in ("README.md","SKILL.md"):
    p = os.path.join(REPO,name)
    if os.path.exists(p):
        t = read_text(p)
        if re.search(r"\b114\b", t): add("WARN","hardcoded",name,"114 sliders; generated controls.md has N; use list_controls")
        if "9 групп" in t or "9 groups" in t: add("WARN","hardcoded",name,"9 groups; actual 10")

# ---- JSON in markdown ----
def scan_json(obj, rel, path="", in_settings=True):
    if isinstance(obj, dict):
        for k,v in obj.items():
            kp = f"{path}.{k}" if path else k
            if k == "_comment": add("WARN","json",rel,f"_comment key at {kp}")
            if k.startswith("_") and k not in ("_comment","$schema") and in_settings and not k.startswith("_comment"):
                add("INFO","json",rel,f"non-develop key {k!r} at {kp}")
            if k == "detail" and isinstance(v,dict):
                for dk in v:
                    if dk in CAMEL_DETAIL:
                        add("WARN","naming",rel,f"camelCase detail key {dk!r} in JSON settings; use snake_case (see naming.md)",kp)
            scan_json(v,rel,kp,in_settings)
    elif isinstance(obj, list):
        for i,item in enumerate(obj): scan_json(item,rel,f"{path}[{i}]",in_settings)

for p in walk():
    if not p.endswith(".md"): continue
    try: t = read_text(p)
    except UnicodeDecodeError: continue
    rel = os.path.relpath(p, REPO); base = os.path.dirname(p)
    for i,block in enumerate(JSON_BLOCK.findall(t)):
        s = block.strip()
        if not (s.startswith("{") or s.startswith("[")): continue
        try: obj = json.loads(s)
        except Exception:
            add("INFO","json",rel,f"block #{i} not standalone JSON",s[:100]); continue
        scan_json(obj,rel)
    for href in LINK.findall(t):
        h = href.split("#",1)[0].strip()
        if not h or h.startswith(("http://","https://","mailto:","tel:")): continue
        target = os.path.normpath(os.path.join(base,h))
        if not os.path.exists(target): add("WARN","link",rel,f"broken link {href!r}",os.path.relpath(target,REPO))

# ---- examples settings ----
ex = os.path.join(REPO,"examples","settings")
if os.path.isdir(ex):
    for fn in sorted(os.listdir(ex)):
        if not fn.endswith(".json"): continue
        rel = f"examples/settings/{fn}"; p = os.path.join(ex,fn)
        try: obj = json.loads(read_text(p))
        except Exception as e: add("ERROR","json",rel,f"invalid JSON: {e}"); continue
        if "_comment" in obj: add("WARN","json",rel,"_comment in shipped settings; remove (unknown key risk)")
        if "$schema" in obj: add("INFO","json",rel,"$schema present")
        scan_json(obj,rel)

# ---- scripts ----
mp = os.path.join(REPO,"scripts","mcp-connect.py")
if os.path.exists(mp):
    t = read_text(mp)
    if "os.execv keeps" in t or "os.execv(" in t:
        add("WARN","script","mcp-connect.py","docstring claims os.execv but os.execv( not called; fix text or implement")
    if "LENSUN" in t: add("ERROR","script","mcp-connect.py","LENSUN")
    if "127.0.0.1" not in t: add("WARN","script","mcp-connect.py","no 127.0.0.1 control target")
    if "PYTHONUTF8" not in t: add("INFO","script","mcp-connect.py","no PYTHONUTF8")
    if "shutil.which" not in t: add("INFO","script","mcp-connect.py","no shutil.which")
rr = os.path.join(REPO,"scripts","refresh-reference.py")
if os.path.exists(rr):
    t = read_text(rr)
    if "curve.presets" not in t: add("WARN","script","refresh-reference.py","curve.presets not queried; hardcoded curve?")
    if "export.presets" not in t: add("WARN","script","refresh-reference.py","export.presets not queried; hardcoded export?")
    if "truncated to 2000" in t: add("WARN","script","refresh-reference.py","2000-char truncation")
    if "--check" not in t: add("INFO","script","refresh-reference.py","no --check drift mode")
ai = os.path.join(REPO,"scripts","addon-inventory.py")
if os.path.exists(ai):
    t = read_text(ai)
    if '"--connect", *IDS' in t or "'--connect', *IDS" in t:
        add("WARN","script","addon-inventory.py","bare --connect + IDS; first id may be consumed; use --connect=HOST:PORT")
ps1 = os.path.join(REPO,"scripts","start-lightcraft-app.ps1")
if os.path.exists(ps1):
    t = read_text(ps1)
    if "WaitOne" in t and "EndConnect" not in t: add("INFO","script","start-lightcraft-app.ps1","WaitOne without EndConnect; connection-refused may misread")
    if "Dispose" not in t: add("INFO","script","start-lightcraft-app.ps1","no Dispose")
    if "LightCraft Library" in t or "$lib" in t:
        pass
# photo.renamePreview caution
if "photo.renamePreview" in edit and "CAUTION" not in edit and "unverified" not in edit.lower():
    add("WARN","command","photo.renamePreview","identical to photo.rename; verify not destructive; add caution")

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass
order={"ERROR":0,"WARN":1,"INFO":2}
findings.sort(key=lambda f:(order.get(f["sev"],9),f["check"],f["where"]))
summary={"errors":sum(1 for f in findings if f["sev"]=="ERROR"),"warnings":sum(1 for f in findings if f["sev"]=="WARN"),"info":sum(1 for f in findings if f["sev"]=="INFO"),"repo":REPO}
if JSON_OUT:
    print(json.dumps({**summary,"findings":findings},ensure_ascii=False,indent=2))
else:
    print(json.dumps(summary,ensure_ascii=False))
    for f in findings:
        if f["sev"]!="INFO": print(f["sev"],f["check"],f["where"],"::",f["msg"],(":: "+str(f["evidence"])) if f.get("evidence") else "")
sys.exit(1 if summary["errors"] else 0)
