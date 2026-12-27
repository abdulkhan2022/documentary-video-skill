# Stage 6: the characters

They make the characters in an image tool, because drawn-in-code people look stiff. You draw the places, maps and effects in code. That keeps the job at tens of images, not hundreds.

## 1. Choose one look

Ask for, or suggest, one style and keep it for the whole channel. Put it in `style.txt` (start from `templates/style.txt`). If they have an image they like and are allowed to use, they attach it as `STYLE_REFERENCE.png` for its drawing style only.

## 2. List the characters

Write `chars.txt`, one line each: `id|who|how to draw`.

```
C01|MASTER. The engineer, 1889, aged 56.|a man with light skin, short grey beard, tired kind eyes. Black frock coat, grey waistcoat, black shoes. One hand on a rolled plan. Proud expression.
C02|The same engineer, 1909, aged 76. SAME FACE as C01.|the same man as C01, white beard, slightly bent, walking stick. Worried expression.
V01|A crane, 1888.|a tall wooden crane seen exactly from the side, facing right. Empty, no people.
```

- One line for each age or big change of clothes. Mark the first as `MASTER`, later ones `SAME FACE as C01`.
- Give age, skin, hair, face, clothes, shoes, pose, expression. Check the clothes against the year.
- Don't name real people. Image tools often refuse or skip them, and a description gives a drawing instead of a copy of a photo.
- Avoid the background colour in clothes. The default is green. For a film full of green things set `"key": "magenta"` in `project.json`.
- Vehicles and animals: from the side, facing right, nobody inside.
- Give people who move with their arms a clear pose. They will slide and lean, but not bend.

## 3. Make the prompt file

```bash
python3 SKILL/scripts/build_prompts.py
```

It checks that every id in the script has a line and every line is used, then writes `out/CHARACTER_PROMPTS.txt`. This is one paste for the whole batch. It tells the tool to work without questions and to write each id before its image.

Give them these steps:
1. Open a new chat in your image tool and attach `STYLE_REFERENCE.png`, if there is one.
2. Paste the whole file. Send.
3. If it stops, send any letter.
4. Download the images and name them by id, `C01.png`. If that is too much work, send them as they are and I will match them.

Long batches drift: after 20 or so, the tool may repeat a face. For more than 30 characters use `--split 25`, which writes several files, each complete on its own.

## 4. When the images arrive

1. Copy them to `images/`. Never change the originals.
2. Look at every image. Check it against its line: right person, right age, nothing cut off, only one figure, no writing, no extra weapon.
3. If names are missing, match by looking. Tell them about any you are unsure of.
4. Make the cut-outs:

```bash
python3 SKILL/scripts/cutout.py
```

5. Open `out/cutouts_sheet.jpg` and look for green edges, missing hands and holes in clothes.
6. For missing or wrong ones run `build_prompts.py --only C08,C14` and send them only that file.
