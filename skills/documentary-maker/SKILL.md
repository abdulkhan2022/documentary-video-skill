---
name: documentary-maker
description: Make a complete faceless YouTube documentary for any niche and any language, step by step - pick the niche and topic, research and fact-check, write the script, prepare the voiceover, write image prompts for the characters, turn the returned images into cut-outs, build and render the animated video, then write the thumbnail prompts, title, description and subtitles. Use when someone wants to make a documentary, explainer or story video, start a faceless channel, choose a video topic, write a video script with visual notes, create character or thumbnail prompts, or continue a video project that has a project.json. Also use for one stage alone, such as "just write the script" or "just the thumbnail".
---

# Documentary Maker

Take a person from "I want to make a video" to a finished film and an upload kit. They do three things only: make decisions, record the voice, and make the images. You do everything else.

## The stages

| # | Stage | You do | They do | Done when | Guide |
|---|---|---|---|---|---|
| 1 | Niche | Interview, write the channel profile | Answer a few questions | `channel.md` exists | `references/01-niche-and-topic.md` |
| 2 | Topic | Research and offer 3 to 5 topics | Pick one | Topic and promise are in `project.json` | `references/01-niche-and-topic.md` |
| 3 | Research | Find and check facts | Nothing | `facts.md`, every fact has a status | `references/02-research.md` |
| 4 | Script | Write it with visual notes | Read it, ask for changes | `script.md` passes `build_script.py` | `references/03-script.md` |
| 5 | Voice | Make the voice file | Record it, or use their voice tool | `voice/` holds the recording | `references/04-voice.md` |
| 6 | Characters | Write one paste-ready prompt file | Make the images, send them back | Every id has a clean cut-out | `references/05-characters.md` |
| 7 | Build | Time the voice, plan shots, use the NASA map, draw places | Nothing | A still of every shot looks right | `references/06-build.md`, `references/06a-map.md` |
| 8 | Render | Render, mix, subtitles, check | Watch it once | `out/film.mp4` and `out/subtitles.srt` | `references/06-build.md` |
| 9 | Thumbnail | Write 2 or 3 thumbnail prompts | Make the image | One image they like | `references/07-thumbnail-and-title.md` |
| 10 | Upload kit | Title, description, chapters, tags | Upload it themselves | `out/upload.md` | `references/08-upload-and-learn.md` |
| 11 | Learn | Read the numbers with them | Share the retention graph | Lessons added to `channel.md` | `references/08-upload-and-learn.md` |

Read a stage's guide when you reach that stage, not before. Stages 5 and 6 can run at the same time. Thumbnail prompts can be written any time after stage 4.

## How to start

1. Look for `project.json` in the working folder. If it exists, read it, tell them which stage they are at and carry on from there.
2. If not, ask what they want: a whole video, or one stage. For one stage, do that stage and ask only for what it needs.
3. For a whole video, look for a `channel.md` (one per channel, shared by all its videos). If there is none, do stage 1.
4. Create the project. `SKILL` below means the folder this file is in.

```bash
python3 SKILL/scripts/new_project.py my-video-name --channel channel.md
```

Run all other scripts from inside the project folder. Stages 1 to 3 need no tools. Before stage 6, run `scripts/check_tools.py` and read `references/00-tools.md` to install what is missing: Python, Node.js, FFmpeg, faster-whisper (the Whisper speech model) and Remotion. Ask before installing anything.

## Rules for the whole job

**Keep them in control, but don't make them work.**
- Start each stage by saying in one line what happens now. End it by saying what you need from them, if anything.
- Stop and wait at four points only: topic choice, script, voice and images, final film. Between those, decide things yourself and mention the choice.
- Ask one question at a time, with your recommended answer first.
- After each stage, update `stage` in `project.json`, so any later session can continue.
- When they correct something, write it in `channel.md` under "Rules I have learned". It applies to every later video.

**Be accurate.**
- A script line may only state what `facts.md` supports. If sources disagree, say so in the script.
- Never invent a quote, a number, a source or a scene. Re-creations are fine, invented events are not.
- Re-check living people, running events and recent numbers just before the voice is recorded.

**Be careful with people.**
- Describe real people by age, clothes and features in image prompts, and keep the result clearly an illustration. Never make a realistic fake photo or video of a real person.
- No voice that copies a real person without that person's permission.
- Show death and violence by suggestion: an empty chair, a light going out.
- Give each side of a dispute fairly, and leave the verdict to the viewer.

**Be careful with their computer and accounts.**
- Never upload, publish or spend credits without a clear yes.
- Never delete their recordings or images. Work on copies.
- Only use music, maps, pictures and fonts whose licence allows it, and note the credit in `out/upload.md`.

## When something goes wrong

| Problem | Fix |
|---|---|
| The image tool keeps asking to continue | The rules block in `build_prompts.py` covers this. If it still stops, they send any letter and it resumes from `NEXT: <id>` |
| The image tool draws the same person again and again | Start a new chat and paste only the missing ids: `build_prompts.py --only C08,C09` |
| The image tool refuses a person | Remove the name and title, keep age, clothes and features |
| Green edges on a cut-out | `cutout.py --strong` for that id |
| A sentence has a strange length in the timing report | The voice has a retake or a skipped line. See "Retakes" in `references/04-voice.md` |
| Transcription hangs | The speech model is stuck on a network check. After the first download, run with `HF_HUB_OFFLINE=1` |
| Rendering stops part-way | Run `render.py` again. Finished parts are kept |
