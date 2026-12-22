import { z } from "zod";

const id = z.string().regex(/^[a-z0-9]+(?:-[a-z0-9]+)*$/, "Use small letters, numbers and hyphens only").max(80);
const text = (max: number) => z.string().trim().max(max);
const required = (max: number, name: string) => text(max).min(1, `${name} is empty`);

/** Media lives in /public or in Vercel Blob. Other origins and schemes are rejected. */
const media = z.string().max(600).refine((v) => /^\/(?!\/)[\w\-./%]+$/.test(v) || /^https:\/\/[\w.-]+\/\S+$/.test(v), "Not a valid file address");
const optionalUrl = z.union([z.literal(""), z.url({ protocol: /^https$/, error: "Links must start with https://" }).max(600)]);

export const videoSchema = z.object({
  id,
  title: required(120, "The video title"),
  client: id,
  kind: required(40, "The video type"),
  summary: text(600),
  tags: z.array(required(40, "A tag")).max(8),
  src: media,
  preview: z.union([z.literal(""), media]),
  poster: media,
  width: z.number().int().positive().max(10000),
  height: z.number().int().positive().max(10000),
  duration: z.number().nonnegative().max(36000),
  featured: z.boolean(),
  published: z.boolean(),
  link: optionalUrl,
});

export const clientSchema = z.object({ id, name: required(80, "The client name"), what: text(120), url: optionalUrl });

export const sectionSchema = z.object({
  id,
  title: required(120, "The section title"),
  body: text(4000),
  media: z.union([z.literal(""), media]),
  mediaType: z.enum(["none", "image", "video"]),
  buttonLabel: text(60),
  buttonUrl: optionalUrl,
  published: z.boolean(),
});

export const siteSchema = z.object({
  headline: required(160, "The headline"),
  intro: text(400),
  whatsapp: z.string().regex(/^\d{10,15}$/, "WhatsApp number: digits only, with the country code (91...)"),
  email: z.email(),
  instagram: z.string().regex(/^[\w.]{1,30}$/, "Instagram username, without @"),
  editPrice: text(80),
  coursePrice: z.number().int().positive().max(1_000_000),
  courseTitle: required(120, "The course title"),
  courseIntro: text(800),
  coursePoints: z.array(required(200, "A course point")).max(12),
  courseFormat: text(400),
  upiId: z.union([z.literal(""), z.string().regex(/^[\w.\-]{2,256}@[a-zA-Z][\w.\-]{1,64}$/, "UPI ID looks wrong. Example: name@okaxis")]),
  about: text(2000),
  faqs: z.array(z.object({ q: required(200, "A question"), a: required(1200, "An answer") })).max(20),
});

export const contentSchema = z
  .object({
    version: z.number().int().positive(),
    site: siteSchema,
    clients: z.array(clientSchema).max(60),
    videos: z.array(videoSchema).max(500),
    sections: z.array(sectionSchema).max(20),
  })
  .superRefine((c, ctx) => {
    const clientIds = new Set(c.clients.map((x) => x.id));
    for (const [name, list] of [["videos", c.videos], ["clients", c.clients], ["sections", c.sections]] as const) {
      const seen = new Set<string>();
      for (const item of list) {
        if (seen.has(item.id)) ctx.addIssue({ code: "custom", message: `Two ${name} have the same address: ${item.id}` });
        seen.add(item.id);
      }
    }
    for (const v of c.videos) if (!clientIds.has(v.client)) ctx.addIssue({ code: "custom", message: `"${v.title}" has no client selected` });
  });

export type Video = z.infer<typeof videoSchema>;
export type Client = z.infer<typeof clientSchema>;
export type ExtraSection = z.infer<typeof sectionSchema>;
export type Site = z.infer<typeof siteSchema>;
export type Content = z.infer<typeof contentSchema>;

export const MAX_VIDEO_BYTES = 200 * 1024 * 1024;
export const VIDEO_TYPES = ["video/mp4", "video/webm"];
export const IMAGE_TYPES = ["image/webp", "image/jpeg", "image/png"];
