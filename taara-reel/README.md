# Taara ERP — Attendance Reel

**Deliverable:** `output/taara_attendance_reel.mp4` (1080×1920 · 30 fps · H.264 · AAC 256k · 43.0 s · −14 LUFS / −1.1 dBTP, Instagram-ready)
`output/cover_frame.jpg` is a suggested Reels cover.

## Edit overview
| Out time | Shot | What's on screen |
|---|---|---|
| 0.0–1.1 | Speaker, punch-out zoom | Hook: "while building **ATTENDANCE** in Taara" (keyword sits *behind* her head) |
| 1.1–2.5 | **B-roll 1** | Real Taara *Institutional Attendance Dashboard* + register cards in 3D |
| 2.5–4.4 | Speaker | "we asked one **SIMPLE** question." |
| 4.45–7.3 | **B-roll 2** | "Present *or* Absent?" — live roll-call: P/A ticks synced to her words, cursor submits, "Job done ?" |
| 7.3–9.8 | Speaker, punch-ins + shake | "is the attendance **DONE?**" → "actually… **NO.**" (music drop) |
| 9.8–19.4 | Speaker on **green duotone wall** | Six feature chips appear *behind* her as she names them |
| 12.9–15.05 | **B-roll 3** (stripe wipe) | Daily trends line chart → class-wise bar chart |
| 16.1–17.9 | **B-roll 4** | Phone: parent "ABSENT" alert + attendance report card |
| 19.45–21.7 | Speaker | "that's why in *Taara*, attendance is…" |
| 21.7–23.3 | **B-roll 5** | "Just a *tick-mark?*" — tick draws, red strike, tick falls → "Not in *Taara.*" |
| 23.3–26.1 | **B-roll 6** | Real Principal Desk dashboard in 3D, *Attendance watch* tile pops out and connects to Students/Exams/Parents/Reports |
| 26.1–27.5 | Speaker | "designed as a **CORE PART**" |
| 27.5–30.2 | Speaker + **B-roll 7 overlay** | "marking should be **SIMPLE.**" — one-tap "Mark all present" card |
| 30.2–33.7 | Speaker | **85.3%** behind her head · "attendance data **MANAGEMENT** actually uses." |
| 33.7–35.3 | Speaker close-up | "only possible with" + Taara ERP logo pop |
| 35.3–41.1 | Speaker | "more features like this?" → **CURIOUS?** → **COMMENT** + typing "TAARA" comment card |
| 41.1–43.0 | End card (stripe wipe) | Logo build · "Your school. *One connected ERP.*" · taaraerp.com |

Language: she speaks Telugu; on-screen text is an English adaptation (see `analysis/REFERENCE_ANALYSIS.md` for the full word-timed script).

## Suggested Instagram caption
> Is attendance just Present / Absent? ✅❌
> In Taara, attendance is a core part of a complete student tracking system — daily trends, class-wise records, absent alerts to parents, and reports your management actually uses.
> Curious about more features like this? Comment **TAARA** and we'll reach out. 💚
> 🌐 taaraerp.com
> #TaaraERP #SchoolERP #SchoolManagementSoftware #AttendanceManagement #Principal #EdTechIndia #SchoolAdmin

## Project layout
- `brand/` — brand guide (palette, type, logo, voice), keyed logo, fonts.
- `analysis/` — reference + source breakdown (12 fps), transcript/EDL.
- `src/comp/` — motion-graphics engine (HTML/CSS/JS, deterministic `render(t)`), `timeline.js` = every caption, B-roll, transition and the SFX cue sheet.
- `src/compose.py` + `plate.json` — speaker plate: HLG→SDR, jump cuts, punch-in zooms, whip blur, green duotone, person-matte compositing.
- `src/audio.py` — voice edit, music bed (Mixkit "Curiosity", drop aligned to "NO."), SFX placement (Mixkit, free licence).

### Re-render
```bash
cd src/comp && node render.js 0 1290 ../../ov       # overlay frames (back+front layers stacked 1080x3840)
cd .. && python3 compose.py video ../ov out.mp4      # needs sdr.mp4 + mask.mp4 + faces.json from tools/seg.py
python3 audio.py                                     # stems -> mix with the ffmpeg chain in the session notes
```
