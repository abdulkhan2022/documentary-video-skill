#!/usr/bin/env python3
"""Check that everything the skill needs is installed. Installs nothing; prints the command for what is missing."""
import importlib.util, platform, re, shutil, subprocess, sys

OS = platform.system()
HOW = {
    "Python 3.10+": {"Darwin": "brew install python", "Windows": "winget install Python.Python.3.12", "Linux": "sudo apt install python3 python3-venv"},
    "Node.js 18+": {"Darwin": "brew install node", "Windows": "winget install OpenJS.NodeJS.LTS", "Linux": "see https://nodejs.org/en/download"},
    "FFmpeg": {"Darwin": "brew install ffmpeg", "Windows": "winget install Gyan.FFmpeg", "Linux": "sudo apt install ffmpeg"},
}


def version(cmd, flag="--version"):
    p = shutil.which(cmd)
    if not p:
        return None
    try:
        r = subprocess.run([p, flag], capture_output=True, text=True, timeout=20)
        m = re.search(r"\d+(\.\d+)+", r.stdout + r.stderr)
        return m[0] if m else "installed"
    except (OSError, subprocess.TimeoutExpired):
        return None


bad = 0


def row(name, ok, found, used, fix=""):
    global bad
    bad += not ok
    print(f"{'OK     ' if ok else 'MISSING'}  {name:<16} {found or '-':<10} {used}")
    if not ok:
        print(f"         -> {fix}")


row("Python 3.10+", sys.version_info >= (3, 10), platform.python_version(), "runs the scripts", HOW["Python 3.10+"].get(OS, ""))
n = version("node")
row("Node.js 18+", bool(n) and int(n.split(".")[0]) >= 18, n, "runs the video engine", HOW["Node.js 18+"].get(OS, ""))
for t in ("ffmpeg", "ffprobe"):
    v = version(t, "-version")
    row(t, bool(v), v, "joins, mixes and measures sound and video", HOW["FFmpeg"].get(OS, ""))
pip = f'"{sys.executable}" -m pip install -r "{__file__.replace("check_tools.py", "requirements.txt")}"'
for mod, name, used in (("faster_whisper", "faster-whisper", "listens to the voice and times every word"), ("numpy", "numpy", "sound and picture maths"),
                        ("scipy", "scipy", "cut-outs and music"), ("PIL", "pillow", "opens and saves pictures")):
    ok = importlib.util.find_spec(mod) is not None
    row(name, ok, "installed" if ok else None, used, pip)
print("\nEverything is ready." if not bad else f"\n{bad} missing. Install them, then run this again. Use a virtual environment for the Python packages:\n  python3 -m venv .venv")
sys.exit(bool(bad))
