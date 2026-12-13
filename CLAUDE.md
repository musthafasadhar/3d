# Instructions for Claude

## Skills the user has installed (always remember these)

- **ffmpeg-skill**: video and audio editing with local FFmpeg. Kept in `.claude/skills/ffmpeg-skill`. Installed with `npx ffmpeg-skill`.
- **figma-designer**: design work in Figma. Kept in `.agents/skills/figma-designer`.
- **landing-page-design**: landing pages and web UI. Kept in `.agents/skills/landing-page-design`.
  Both design skills were installed with `npx skills add elayadesign/ai-design-skills`.

When the user tells you about a new skill or asks you to install one, add it to this list and commit it, so later sessions know about it too.

## Video editing rule

Whenever the user asks you to **edit** a video, or do any kind of video or audio editing (cut, trim, join, captions, reels, shorts, speed, audio, exports and so on), invoke the **ffmpeg-skill** first and use it to do the work. Also use any other installed skill that fits the task.

If ffmpeg-skill is missing from the available skills, run `npx --yes ffmpeg-skill` to reinstall it before you start.
