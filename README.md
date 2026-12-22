# Sardhar Musthafa, Claude video editor

Portfolio site with a 3D opening, a video wall, an order form that opens WhatsApp, a ₹50 course and an admin panel at `/admin`.

Built with Next.js, TypeScript and Three.js. Runs on Vercel's free plan. The site and the admin panel are one project.

## Put it online

1. On [vercel.com/new](https://vercel.com/new), import this repository and press Deploy.
2. Open **Settings, Environment Variables** and add `ADMIN_PASSWORD` (10 characters or more).
3. Open **Storage**, create a **Blob** store with **public** access and connect it to this project.
4. Open **Deployments** and redeploy the latest one.
5. Go to `your-site.vercel.app/admin` and sign in.

Without step 2 the admin panel stays locked. Without step 3 the site works, but the admin panel can't save.

## Use the admin panel

| Tab | What it does |
| --- | --- |
| Videos | Add, edit, hide, reorder or delete videos. The cover image, size and length are read from the file. |
| Clients | The client list, and the choices in the video form. |
| Extra sections | Add anything new to the page: an offer, a review, a workshop. |
| Site text | Headline, prices, WhatsApp number, UPI ID, course details, questions and answers. |

Changes go live as soon as they are saved.

Keep uploads under about 10 MB each. The free Blob plan has 1 GB of storage, and Vercel pauses the store if you go over a free limit. The Videos tab shows how much is used.

## Where things are

| Path | What it is |
| --- | --- |
| `content/seed.json` | The starting content. **It is only used until the first save in the admin panel.** After that, content lives in Blob storage at `site/content.json`. |
| `public/videos`, `public/previews`, `public/posters` | The starting videos, their 6 second hover previews and cover images. |
| `src/lib/stage.ts` | The 3D opening. The background dots take colour, size and height from the video that is playing. |
| `src/lib/schema.ts` | The rules every saved piece of content must pass. |
| `src/lib/store.ts` | Reads and saves content. |
| `src/app/admin` | The admin panel. |

## Run it on a computer

```bash
npm install
ADMIN_PASSWORD=choose-a-password npm run dev
```

Open http://localhost:3000. Changes made in the admin panel are saved in `.local-data/`, not online.
