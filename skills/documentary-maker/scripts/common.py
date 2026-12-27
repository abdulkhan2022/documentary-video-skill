"""Shared helpers. Every script runs from inside a project folder (the one with project.json)."""
import json, re, shutil, sys
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent
MOODS = ("calm", "excited", "scared", "sad")
CJK = r"\u3040-\u30ff\u3400-\u9fff\uf900-\ufaff"


def stop(msg):
    sys.exit("STOP: " + msg)


def project():
    p = Path("project.json")
    if not p.exists():
        stop("no project.json here. Run this from inside the project folder (new_project.py makes one).")
    return json.loads(p.read_text("utf-8"))


def load(path, hint=""):
    p = Path(path)
    if not p.exists():
        stop(f"{path} is missing. {hint}")
    return json.loads(p.read_text("utf-8"))


def save(path, data):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(json.dumps(data, ensure_ascii=False, indent=1), "utf-8")


def tool(name):
    p = shutil.which(name)
    if not p:
        stop(f"{name} is not installed. Run check_tools.py to see how to install it.")
    return p


def tokens(text):
    """Split into display tokens that join back to the text. Chinese and Japanese split by character."""
    return re.findall(rf"[{CJK}][^\w\s]*\s*|[^\s{CJK}]+\s*", text)


def clock(t, ms=False):
    n = int(round(t * 1000))
    h, m, s = n // 3600000, n // 60000 % 60, n // 1000 % 60
    if ms:
        return f"{h:02d}:{m:02d}:{s:02d},{n % 1000:03d}"
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"
