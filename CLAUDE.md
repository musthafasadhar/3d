# Instructions for Claude

## Skills the user has installed (always remember these)

- **ffmpeg-skill**: video and audio editing with local FFmpeg. Kept in `.claude/skills/ffmpeg-skill`. Installed with `npx ffmpeg-skill`.
- **figma-designer**: design work in Figma. Kept in `.agents/skills/figma-designer`.
- **landing-page-design**: landing pages and web UI. Kept in `.agents/skills/landing-page-design`.
  Both design skills were installed with `npx skills add elayadesign/ai-design-skills`.
- **voicestudio**: AI voice work through the VoiceStudio app (https://github.com/debpalash/voicestudio): text-to-speech with saved or designed voices, voice cloning, transcription, subtitles (srt/vtt), dubbing and narration. Kept in `.agents/skills/voicestudio`. Installed with `npx skills add debpalash/voicestudio --skill voicestudio`. It needs a running VoiceStudio backend (default `http://localhost:3900`); check `GET /health` first and say so plainly if it isn't running.

## Plugins

- **claude-video-vision** (https://github.com/jordanrendric/claude-video-vision): lets Claude watch and understand videos (frames via ffmpeg plus audio transcription). Enabled for this project in `.claude/settings.json`. Commands: `/watch-video <file or YouTube URL> "question"` and `/claude-video-vision:setup-video-vision`. Use it to look at a video before editing it.
  The `/plugin` command doesn't work in cloud sessions. Install plugins with the CLI instead: `claude plugin marketplace add <url>` then `claude plugin install <name>@<marketplace> --scope project`.

## VoiceStudio app

The voicestudio skill needs the VoiceStudio backend running. In a cloud session, set it up like this (CPU only, no GPU):

```sh
git clone --depth 1 https://github.com/debpalash/voicestudio.git /home/user/VoiceStudio
cd /home/user/VoiceStudio
uv sync --locked --no-group cuda --group cpu
uv run --no-sync python scripts/setup.py
nohup uv run --no-sync python backend/main.py > /tmp/voicestudio.log 2>&1 &
curl http://localhost:3900/health
```

Models are not included. Ask the user before downloading one (say its size and license), then use `POST /models/install`.

## Sound tools

These live outside the repo, so a fresh cloud session must reinstall them (Python 3 and ffmpeg are already there):

- **Earshot** (https://github.com/Leonxlnx/earshot): listens to audio files for you (describe, match, rank, find, compare, realness, critique, measure) and makes sound effects from a request in words. Install:
  ```sh
  pip install torch --index-url https://download.pytorch.org/whl/cpu
  pip install "earshot[listen] @ git+https://github.com/Leonxlnx/earshot"
  earshot doctor --fetch
  ```
- **real-sfx** skill (https://github.com/Clipwing/skills, folder `skills/real-sfx`): adds real recorded sound effects to a video on the exact frame. Install:
  ```sh
  git clone --depth 1 https://github.com/Clipwing/skills /tmp/clipwing
  mkdir -p ~/.claude/skills && cp -r /tmp/clipwing/skills/real-sfx ~/.claude/skills/real-sfx
  cd ~/.claude/skills/real-sfx && python3 scripts/setup.py check
  ```
  It has no sound library of its own (only built-in UI sounds). Add sound folders with `python3 scripts/setup.py add-library NAME PATH --index`.
- **Openverse** (no install): free API at `https://api.openverse.org/v1/audio/?q=WORDS`, which finds Creative Commons sounds. Add `&license=cc0` for sounds free to use anywhere. Sound files mostly come from `cdn.freesound.org`. Always credit the author when the licence asks for it.

When the user tells you about a new skill or asks you to install one, add it to this list and commit it, so later sessions know about it too.

## Video editing rule

Whenever the user says **edit** about a video, or asks for any kind of video or audio editing (cut, trim, join, captions, reels, shorts, speed, audio, voiceover, dubbing, exports and so on), load and use **ALL** of these, every time:

1. **claude-video-vision** plugin (`video-perception` / `watch-video` skills and `video_*` tools): watch the video first so you understand what's in it.
2. **ffmpeg-skill**: do the actual editing.
3. **voicestudio**: voiceovers, narration, dubbing, voice cloning, and transcribing speech for captions. Start the VoiceStudio backend first if it isn't running (see below).
4. **landing-page-design** and **figma-designer**: for any on-screen design work, such as titles, text overlays, thumbnails, colours and layout.
5. **real-sfx**: sound effects (whooshes, hits, clicks, typing, UI sounds) placed on the right frames.
6. **Earshot**: listen to and check every sound and the final mix before handing it over.
7. **Openverse**: search for free sound effects and music when the user's library has nothing that fits.
8. Any skill or tool added to this file later.

If ffmpeg-skill is missing from the available skills, run `npx --yes ffmpeg-skill` to reinstall it before you start.
