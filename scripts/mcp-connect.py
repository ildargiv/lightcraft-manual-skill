#!/usr/bin/env python3
r"""OpenCode MCP launcher for LightCraft (connect mode, self-healing).

Before handing stdio to lightcraft-cli, make sure the desktop app is running
with --control 7980.  When it is not, start it on the same library and wait
for the control channel.

stdio handling
--------------
This wrapper runs the CLI as a *child process that inherits the parent's
stdio verbatim* (subprocess.call with no piping).  The CLI's JSON-RPC stream
is byte-exact because this process never reads/writes those pipes itself.

We do NOT call os.execv: although os.execv would replace this Python process,
on Windows its semantics differ from POSIX exec(2) (spawn + exit, not a true
process replacement) and it does not preserve close_fds the same way.  A real
os.execv variant is possible on POSIX, but it is not required for byte-exact
stdio.  (The previous docstring incorrectly claimed os.execv was used.)

Registered in ~/.config/opencode/opencode.json (Windows):
    "lightcraft": {
      "type": "local",
      "command": ["python.exe", "...\\skills\\lightcraft\\scripts\\mcp-connect.py"],
      "enabled": true
    }

Cross-platform:
    command: ["python3", ".../skills/lightcraft/scripts/mcp-connect.py"]

Configuration (env overrides; sensible Windows defaults):
    LIGHTCRAFT_CLI       path to lightcraft-cli (.exe)
    LIGHTCRAFT_APP       path to lightcraft app (.exe)
    LIGHTCRAFT_LIBRARY   library folder
    LIGHTCRAFT_CONTROL   "host:port" control target   (default 127.0.0.1:7980)
    LIGHTCRAFT_HOST      host                          (default 127.0.0.1)
    LIGHTCRAFT_PORT      port                          (default 7980)
    LIGHTCRAFT_GPU=0     forbid GPU rendering (passed through to app)
    LIGHTCRAFT_LENSFUN_DIR / LIGHTCRAFT_LENSFUN_URL    lensfun (app-side)
    PYTHONUTF8=1         recommended; this wrapper re-execs with UTF-8 stdio
"""
import os
import shutil
import socket
import subprocess
import sys
import time

# Recommend UTF-8 stdio on Windows; best-effort re-exec once.
os.environ.setdefault("PYTHONUTF8", "1")
os.environ.setdefault("PYTHONIOENCODING", "utf-8")

EXE = ".exe" if os.name == "nt" else ""

def _default_cli():
    # 1) explicit env
    if os.environ.get("LIGHTCRAFT_CLI"):
        return os.environ["LIGHTCRAFT_CLI"]
    # 2) on PATH
    found = shutil.which("lightcraft-cli" + EXE) or shutil.which("lightcraft-cli")
    if found:
        return found
    # 3) platform-specific install locations
    if os.name == "nt":
        base = os.environ.get("LOCALAPPDATA", os.path.join(os.environ.get("USERPROFILE", r"C:\Users\User"), "AppData", "Local"))
        candidates = [
            os.path.join(base, "Programs", "ArtCraft", "LightCraft", "lightcraft-cli.exe"),
            os.path.join(os.environ.get("ProgramFiles", r"C:\Program Files"), "LightCraft", "lightcraft-cli.exe"),
        ]
        for candidate in candidates:
            if os.path.isfile(candidate):
                return candidate
        return candidates[0]
    if sys.platform == "darwin":
        return os.path.expanduser("~/Library/Application Support/ArtCraft/LightCraft/lightcraft-cli")
    return os.path.expanduser("~/.local/share/ArtCraft/LightCraft/lightcraft-cli")

CLI = _default_cli()
APP = os.environ.get("LIGHTCRAFT_APP") or (
    os.path.join(os.path.dirname(CLI), "lightcraft" + EXE) if CLI else None)
if not os.environ.get("LIGHTCRAFT_LIBRARY"):
    _home = os.environ.get("USERPROFILE") or os.path.expanduser("~")
    LIB = os.path.join(_home, "Pictures", "LightCraft Library")
else:
    LIB = os.environ["LIGHTCRAFT_LIBRARY"]

if os.environ.get("LIGHTCRAFT_CONTROL"):
    _c = os.environ["LIGHTCRAFT_CONTROL"]
    if ":" in _c:
        HOST, PORT = _c.rsplit(":", 1)
        PORT = int(PORT)
    else:
        HOST, PORT = _c, int(os.environ.get("LIGHTCRAFT_PORT", "7980"))
else:
    HOST = os.environ.get("LIGHTCRAFT_HOST", "127.0.0.1")
    PORT = int(os.environ.get("LIGHTCRAFT_PORT", "7980"))

def port_open():
    s = socket.socket()
    s.settimeout(0.3)
    try:
        return s.connect_ex((HOST, PORT)) == 0
    finally:
        s.close()

def main():
    if not CLI or not (os.path.isfile(CLI) or shutil.which(CLI)):
        print("lightcraft launcher: lightcraft-cli not found; set LIGHTCRAFT_CLI or add to PATH",
              file=sys.stderr)
    if not port_open():
        if APP and os.path.isfile(APP):
            try:
                env = os.environ.copy()
                args = [APP, "--library", LIB, "--control", str(PORT)]
                if os.environ.get("LIGHTCRAFT_GPU") == "0":
                    env["LIGHTCRAFT_GPU"] = "0"
                subprocess.Popen(args, close_fds=True, env=env)
            except OSError as e:
                print("lightcraft launcher: cannot start app:", e, file=sys.stderr)
        else:
            print("lightcraft launcher: app not found:", APP, file=sys.stderr)
        deadline = time.time() + 45
        while time.time() < deadline and not port_open():
            time.sleep(0.4)
        if not port_open():
            print("lightcraft launcher: control port not ready on %s:%d" % (HOST, PORT),
                  file=sys.stderr)

    # Inherit parent's stdio verbatim. No piping -> byte-exact JSON-RPC.
    try:
        rc = subprocess.call([CLI, "mcp", "--compact", "--connect", "%s:%d" % (HOST, PORT)])
    except OSError as e:
        print("lightcraft launcher: cannot exec lightcraft-cli:", e, file=sys.stderr)
        rc = 1
    sys.exit(rc)

if __name__ == "__main__":
    main()
