# Stage 5: the voice

`build_script.py` writes `voiceover.txt`, with only the words to be spoken. Offer both ways:

**Their own voice.** A quiet room, a phone or microphone a hand's width away, one chapter per file. After a mistake, pause and say the whole sentence again.

**A voice tool.** Any text-to-speech service they already use. Steps to give them:
1. Choose one voice and keep it for the whole channel.
2. Test the first paragraph. Fix the speed before doing the rest.
3. If the tool reads `[calm]` aloud, use the plain version: `build_script.py --plain`.
4. If it says a name wrong, add it to `say_as` in `project.json`, for example `{"Cem": "Jem"}`. Only the voice file changes; subtitles keep the correct spelling.
5. Download as WAV if possible.

Don't generate a voice or spend credits yourself unless they ask. Some voice tools need a paid plan for commercial use, so tell them to check.

Put the files in `voice/`. With several files, name them in order: `01.wav`, `02.wav`.

## Retakes

People re-record a section and don't mention it. `align.py` compares the recording with the script and lists every sentence with a strange length:

- **Very long:** a retake or an extra passage. Listen there, keep the later take, cut the first one at a silence, on a copy of the file.
- **Extra speech:** words that are not in the script. Usually a retake: keep the later one.
- **Around years and big numbers** the timing can be off by a second or two, because the speech model writes numbers in its own way. Check those shots by eye.
- **Very short, or "not heard":** the line was skipped. Tell them which one. Either they record it, or remove it from the script.

## News chapters

Write such a chapter last and record it last, as its own file. Check the news again on that day.
