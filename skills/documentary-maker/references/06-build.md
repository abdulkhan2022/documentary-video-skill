# Stages 7 and 8: build and render

## 1. Time the voice

First run `check_tools.py` (see `00-tools.md`).

```bash
python3 SKILL/scripts/align.py          # needs voice/ and lines.json
```

It joins the voice files, transcribes them on this computer, and matches each script word to its moment. It writes `timing.json`, `voice/full.wav` and `out/subtitles.srt`. Read its report and fix anything it lists (see "Retakes" in `04-voice.md`).

The subtitles use the script's spelling, not the transcript's.

## 2. Plan the shots

Write `shots.json`: a list of shots in order. Each is tied to a sentence, never to a second, so it stays right if the voice changes.

```json
[
  {"at": "0.0", "bg": "map", "view": [[20, 30, 200], [2.35, 48.85, 12]], "pins": [{"lon": 2.35, "lat": 48.85, "text": "PARIS", "at": "0.0~0.5"}]},
  {"at": "0.1+0.5", "bg": "room", "actors": [{"id": "C01", "x": 0.35, "h": 0.8, "enter": "left"}], "label": "PARIS, 1909"},
  {"at": "1.0", "bg": "image:harbour.jpg", "actors": [{"id": "V01", "x": 0.2, "to": 0.7, "h": 0.4}], "freeze": 2.5}
]
```

`"3.1"` means paragraph 3, sentence 1. Both count from 0 through the whole script, and `out/script_for_reading.md` shows the numbers. `+0.5` adds half a second and `~0.5` means halfway through the sentence.

| Key | Meaning |
|---|---|
| `bg` | `map`, `room`, `street`, `field`, `sea`, `night`, `plain`, `image:<file in public/>`, or a set you added |
| `view` | Camera path, start and end: `[x, y, zoom]`, x and y from 0 to 1. For a map: `[longitude, latitude, width in degrees]` |
| `actors` | `id`, `x` (0 to 1), `h` height (0 to 1.4), `y` for the feet, `to` to move, `flip`, `enter`: `left`, `right`, `up`, `fade`, `at` |
| `pins`, `routes`, `countries`, `borders` | Map marks, see `06a-map.md` |
| `label` | Small text: place or date. Upper case, short |
| `big` | One number or word in the middle of the frame |
| `freeze` | Stop all movement this many seconds after the shot starts |
| `cut` | `false` for a soft crossfade |
| `tint` | A colour laid over the picture, for example `"#2030604d"` |

Rules that keep people watching:
- A new shot every 3 to 4 seconds, and every 2 to 3 seconds in the first minute. The script warns above 7.
- Show what the voice says, when it says it.
- Change the size each time: wide, half figure, face. A face is `h` 1.3 or more, with `y` below the frame.
- Characters look at each other, and at what they talk about.
- Never the same picture twice, except for a planned callback.
- Leave the picture quiet where the script is quiet.

```bash
python3 SKILL/scripts/build_timeline.py
```

## 3. Draw the places

The engine in `video/` has simple starter places. A good film needs its own, so add the important ones to `video/src/sets.tsx`: a shape-based SVG or CSS scene with three layers (far, middle, near) and one light source. Match the line and colours of the characters.

The satellite map is ready to use. Read `06a-map.md` before the first map shot.

If they have picture files for places, use `image:`.

## 4. Look at every shot

```bash
cd video && npm install && cd ..        # first time only, ask first
python3 SKILL/scripts/render.py --stills
```

This makes one still per shot and `out/stills_*.jpg` contact sheets. Look at all of them. Check: the right person, feet on the ground, no head cut off, no text over a face, nothing empty, no mistakes for the year. Fix, then run again for those shots: `--stills --only 12,40-44`.

Then render the first minute with sound and check the movement and timing:

```bash
python3 SKILL/scripts/render.py --until 60
```

For a new channel, show them this minute before rendering the rest.

## 5. Render

```bash
python3 SKILL/scripts/music.py          # quiet background score, mood per chapter
python3 SKILL/scripts/render.py
```

`render.py` works in parts and keeps the finished ones, so it is safe to run again. If you change shots, it re-renders only the parts whose shots changed. After a change to a set or the engine it renders everything again. Don't run two renders at once.

To use their own licensed music, save it as `music.wav` in the project instead of running `music.py`. Avoid sound effects unless they ask.

## 6. Check the film

`render.py` prints length, loudness, black gaps and still moments. Also look yourself at frames from the start, middle and end, and check that the picture matches the subtitle at several points. Say what you checked, and what you could not (you can't truly hear the performance). Ask them to watch it once before they upload.
