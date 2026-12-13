# Instructions for Claude

## Skills the user has installed (always remember these)

- **ffmpeg-skill**: video and audio editing with local FFmpeg. Kept in `.claude/skills/ffmpeg-skill`. Installed with `npx ffmpeg-skill`.
- **figma-designer**: design work in Figma. Kept in `.agents/skills/figma-designer`.
- **landing-page-design**: landing pages and web UI. Kept in `.agents/skills/landing-page-design`.
  Both design skills were installed with `npx skills add elayadesign/ai-design-skills`.
- **voicestudio**: AI voice work through the VoiceStudio app (https://github.com/debpalash/voicestudio): text-to-speech with saved or designed voices, voice cloning, transcription, subtitles (srt/vtt), dubbing and narration. Kept in `.agents/skills/voicestudio`. Installed with `npx skills add debpalash/voicestudio --skill voicestudio`. It needs a running VoiceStudio backend (default `http://localhost:3900`); check `GET /health` first and say so plainly if it isn't running.

When the user tells you about a new skill or asks you to install one, add it to this list and commit it, so later sessions know about it too.

## Video editing rule

Whenever the user asks you to **edit** a video, or do any kind of video or audio editing (cut, trim, join, captions, reels, shorts, speed, audio, exports and so on), invoke the **ffmpeg-skill** first and use it to do the work. Also use any other installed skill that fits the task: for example **voicestudio** for voiceovers, narration, dubbing, voice cloning or transcribing speech for captions.

If ffmpeg-skill is missing from the available skills, run `npx --yes ffmpeg-skill` to reinstall it before you start.
