# Stage 4: the script

## Length

Count about 2.5 spoken words a second. `build_script.py` prints the estimate and warns when it is far from the target. After the first video, put the speaker's real speed in `channel.md` and in `project.json` as `words_per_second`.

| Minutes | Words | Chapters | Characters |
|---|---|---|---|
| 5 | 750 | 4 to 5 | 8 to 12 |
| 10 | 1,500 | 6 to 8 | 15 to 25 |
| 20 | 3,000 | 10 to 13 | 30 to 45 |
| 30 | 4,500 | 15 to 19 | 45 to 60 |

## The opening decides the video

Many viewers leave in the first seconds, and most of the loss happens before two minutes.

- **0 to 8 seconds:** the first frame already moves, and the first line gives the viewer something to look for. No logo, no greeting, no "in this video".
- **8 to 60 seconds:** one real scene, told as if it is happening now. One person, one danger. Stop it at its peak, before we know how it ends.
- **Then** one open question, and straight into the story. Background gets 30 seconds at most.

The pictures must show what the voice is saying at that moment. A calm map under a battle loses people.

Don't open with a list of what is coming or a recap of the best scenes. Don't give away the answer to the question.

Example of an opening that works: "Find Pakistan on this map. Not one. You will find two." The viewer looks, and is already taking part.

## Structure

1. **Opening scene**, frozen at its peak.
2. **How it began:** short.
3. **Rising chapters:** each ends on a question, a turn, or a name the viewer should remember.
4. **The frozen scene again**, now with its ending. Use the same picture.
5. **What it cost, what came after.**
6. **Callback:** return to the first image or line. Its meaning has changed.
7. **One real question** for the comments. Not "please like and subscribe".

Use two or three **threads**: an object, a place or a sentence that comes back with a new meaning each time. A house, a chair, a promise. List them at the top of the script.

Every 60 to 90 seconds something must change: a new place, a new person, a reversal, a silence.

## Style

- Write for the ear: short sentences, everyday words, one idea each. Read it aloud.
- Say "you". Use the present tense in the big scenes.
- Give a picture, not a judgement. "He signs with a borrowed pen", not "it was a humiliating moment".
- Introduce at most one new name per paragraph, and say who the person is each time they return after a gap.
- Turn big numbers into something you can see.
- Use the polite forms the language needs for real people.

## File format

`script.md` is one file:

```
## 00 | The Tower Nobody Wanted
[VISUAL: night map of Paris, moving down fast. C01 at a desk under one lamp. Label "PARIS, 1909".]
[calm] Look at this skyline, and take away one thing.
[VISUAL: the tower fades out. An empty sky.]
[scared|0.9] That was the plan. <break time="400ms"/> And the date was already set.
```

- `## NN | Title` starts a chapter. The title is also the chapter name on YouTube.
- `[VISUAL: ...]` says what we see during the narration below it. Name characters by id: `C01` main person, `F01` group or ordinary person, `V01` vehicle, animal or object.
- `[mood]` or `[mood|speed]` starts a narration paragraph. Moods: `calm`, `excited`, `scared`, `sad`. Speed 0.9 is slower.
- `<break time="400ms"/>` is a pause.

A new visual every one or two sentences is right. Keep text on screen small and rare: place, date, one number.

Then run:

```bash
python3 SKILL/scripts/build_script.py
```

It prints the length and chapter times, and writes `lines.json`, `voiceover.txt` and a readable `out/script_for_reading.md`.

## Before you show it to them

- Does line 1 make sense to somebody who knows nothing?
- Is every claim in `facts.md` with a status that allows it?
- Can you cut the first paragraph? If yes, cut it.
- Does each chapter end with a reason to stay?
- Does the last line connect to the first?
- Is one line said better by silence?

Show them the opening and the chapter list in your message, link the full file, and wait for their yes. Changes are cheap now and expensive after the voice is recorded.
