# Documentary Maker

A skill for [Claude Code](https://claude.com/claude-code) that takes you from "I want to make a video" to a finished YouTube documentary, step by step. For any niche, in any language.

You make the decisions, the voice and the images. Claude does the rest.

| Step | What happens |
|---|---|
| 1. Niche | A short interview, saved as your channel profile |
| 2. Topic | 3 to 5 researched ideas with a score. You pick one |
| 3. Research | A fact sheet. Every claim is checked and marked |
| 4. Script | A full script with visual notes and an opening made to keep viewers |
| 5. Voice | A clean voiceover file. You record it or use your voice tool |
| 6. Characters | One prompt file for all characters. You paste it into your image tool once and bring the images back |
| 7. Build | The voice is timed word by word. Shots, places and a real NASA satellite map are animated |
| 8. Render | The film, with music and subtitles |
| 9. Thumbnail | Prompts with one clear message, plus titles |
| 10. Upload kit | Description, chapters, sources, tags |
| 11. Learn | Your retention numbers become rules for the next video |

## Install

You need [Claude Code](https://claude.com/claude-code). In it, type these two lines, one after the other:

```
/plugin marketplace add abdulkhan2022/documentary-video-skill
```

```
/plugin install documentary-maker@documentary-video-skill
```

Or copy the folder `skills/documentary-maker` into `~/.claude/skills/` (on Windows: `%USERPROFILE%\.claude\skills\`).

## Use

Open an empty folder in Claude Code and say:

> I want to make a documentary video. Help me from the start.

Or ask for one step: "Find me five topics about lost inventions", "Write the script", "Just the thumbnail".

Stop whenever you like. Say "continue my video" in the same folder and it goes on from there.

## What you need

Topics, research and scripts need nothing extra. For building the video, Claude checks your computer and tells you what is missing:

- **Python, Node.js, FFmpeg:** free
- **Whisper** (through faster-whisper): free, runs on your computer
- **Remotion:** free for individuals and small companies, see [their licence](https://www.remotion.dev/license)
- **NASA Blue Marble world map:** included
- **A voice:** your own, or a voice tool such as Cartesia or ElevenLabs
- **An image tool:** such as ChatGPT

All of it is explained in [00-tools.md](skills/documentary-maker/references/00-tools.md).

## Good to know

- The built-in places (room, street, field, sea, night) are simple starters. Claude draws the special places for your story.
- Start with 8 to 12 minutes. A 30-minute film means about 60 characters and 500 shots.
- You upload the video yourself. The skill never publishes anything.
- Check the facts and the rights before you publish. You are responsible for your channel.

## Credits

Map: NASA Earth Observatory, Blue Marble Next Generation. Borders: Natural Earth, through world-atlas. This project is not connected to or endorsed by NASA.

## Licence

MIT, see [LICENSE](LICENSE). The NASA picture and the installed tools keep their own terms.
