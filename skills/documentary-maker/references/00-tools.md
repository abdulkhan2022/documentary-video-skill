# The tools, and how to install them

Run the checker first. It installs nothing. It shows what is missing, and the command for this computer.

```bash
python3 SKILL/scripts/check_tools.py
```

## What does what

| Tool | Used for | Needed from stage | Cost |
|---|---|---|---|
| Claude | Topics, research, script, prompts, shots, code | 1 | The user's plan |
| Python 3.10+ | Runs the scripts | 4 | Free |
| Any voice tool, or a microphone | The narration | 5 | Free to paid. We used Cartesia; ElevenLabs and others work too |
| An image tool | Characters and thumbnail | 6 | We used ChatGPT. Any tool that follows long prompts works |
| Pillow, NumPy, SciPy | Cut the characters out, make the music | 6 | Free |
| faster-whisper | Runs OpenAI's Whisper speech model on this computer. Finds the moment of every spoken word | 7 | Free |
| FFmpeg | Joins recordings, mixes voice and music, sets loudness, joins the film, measures it | 7 | Free |
| Node.js 18+ | Runs the video engine | 7 | Free |
| Remotion and React | Draws every frame of the film from code | 7 | Free for individuals and small companies. Larger companies need a licence: remotion.dev/license |
| NASA Blue Marble | The satellite map. A world picture is included | 7 | Free to use, credit NASA |
| world-atlas, topojson, d3-geo | Country borders and drawing on the map (Natural Earth data) | 7 | Free |

## Install

Ask before running any of these.

**Mac** (with [Homebrew](https://brew.sh)): `brew install python node ffmpeg`
**Windows:** `winget install Python.Python.3.12 OpenJS.NodeJS.LTS Gyan.FFmpeg`
**Linux (Debian, Ubuntu):** `sudo apt install python3 python3-venv ffmpeg`, and Node.js from nodejs.org

Python packages, in a virtual environment next to the video projects:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r SKILL/scripts/requirements.txt
```

On Windows it is `.venv\Scripts\python`. From then on, run every script with that Python.

The video engine, once in each project:

```bash
cd video && npm install
```

## Good to know

- The first run of `align.py` downloads the speech model: about 500 MB for `small`. Then it works offline. `whisper_model` in `project.json` can be `base` (faster) or `medium` (better for difficult languages).
- The first render downloads a small browser that Remotion uses to draw the frames.
- Leave about 10 GB free for a 30-minute film.
- The voice and the video never leave this computer during timing and rendering.
