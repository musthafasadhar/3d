# Notes for Claude

- Next.js App Router, strict TypeScript, plain CSS in `src/app/globals.css`. Run `npm run typecheck` and `npm run build` before pushing.
- Live content is in Vercel Blob, not in `content/seed.json`. Editing the seed does not change a site that has saved content. Change content through `/admin`.
- Keep `public/` under 100 MB in total. Vercel's free plan limits static files. New videos go through the admin panel.
- For a web copy of a finished reel: `ffmpeg -i in.mp4 -vf "scale=608:1080,fps=30" -c:v libx264 -preset slow -crf 29.5 -maxrate 600k -bufsize 2400k -pix_fmt yuv420p -c:a aac -b:a 64k -movflags +faststart out.mp4`
- Design: white dotted paper, ink `#17142b`, and flat cyan, magenta and yellow like a halftone print. No dark theme, gradients or soft shadows. One typeface, Anek Telugu, using its width axis.
- Only publish facts the owner has confirmed. No invented reviews, numbers or clients.
