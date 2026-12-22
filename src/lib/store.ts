import "server-only";
import { promises as fs } from "node:fs";
import path from "node:path";
import { BlobPreconditionFailedError, del, get, list, put } from "@vercel/blob";
import { revalidatePath, revalidateTag, unstable_cache } from "next/cache";
import seed from "@content/seed.json";
import { contentSchema, type Content } from "./schema";

const BLOB_PATH = "site/content.json";
const LOCAL_FILE = path.join(process.cwd(), ".local-data", "content.json");
const TAG = "site-content";

/** `blob` on Vercel once storage is connected, `local` on a computer, `none` when nothing can be saved. */
export type StorageMode = "blob-token" | "blob-oidc" | "local" | "none";

export function storageMode(): StorageMode {
  if (process.env.BLOB_READ_WRITE_TOKEN) return "blob-token";
  if (process.env.BLOB_STORE_ID) return "blob-oidc";
  return process.env.VERCEL ? "none" : "local";
}

export class ConflictError extends Error {}

export type Loaded = { content: Content; etag: string | null };

const seedContent = (): Content => contentSchema.parse(seed);

/** Always reads the latest saved copy. Throws when storage is unreachable, so callers never overwrite with stale data. */
export async function readFresh(): Promise<Loaded> {
  const mode = storageMode();
  if (mode === "none") return { content: seedContent(), etag: null };
  if (mode === "local") {
    try {
      const raw = await fs.readFile(LOCAL_FILE, "utf8");
      const content = contentSchema.parse(JSON.parse(raw));
      return { content, etag: String(content.version) };
    } catch (e) {
      if ((e as NodeJS.ErrnoException).code === "ENOENT") return { content: seedContent(), etag: null };
      throw e;
    }
  }
  const res = await get(BLOB_PATH, { access: "public", useCache: false });
  if (!res || res.statusCode !== 200) return { content: seedContent(), etag: null };
  return { content: contentSchema.parse(await new Response(res.stream).json()), etag: res.blob.etag };
}

export async function save(content: Content, etag: string | null): Promise<Loaded> {
  const next: Content = { ...content, version: content.version + 1 };
  const body = JSON.stringify(next);
  const mode = storageMode();
  let nextEtag: string;
  if (mode === "none") throw new Error("Storage is not connected");
  const before = await readFresh();
  if (before.etag !== etag) throw new ConflictError();
  if (mode === "local") {
    await fs.mkdir(path.dirname(LOCAL_FILE), { recursive: true });
    await fs.writeFile(LOCAL_FILE, body);
    nextEtag = String(next.version);
  } else {
    try {
      const res = await put(BLOB_PATH, body, {
        access: "public",
        contentType: "application/json",
        addRandomSuffix: false,
        cacheControlMaxAge: 60,
        ...(etag ? { ifMatch: etag } : { allowOverwrite: false }),
      });
      nextEtag = res.etag;
    } catch (e) {
      if (e instanceof BlobPreconditionFailedError || (!etag && /already exists/i.test(String(e)))) throw new ConflictError();
      throw e;
    }
  }
  if (mode !== "local") await removeUnused(before.content, next);
  revalidateTag(TAG, { expire: 0 });
  revalidatePath("/", "layout");
  return { content: next, etag: nextEtag };
}

/** Deletes uploaded files that nothing on the site points to any more, so storage doesn't fill up. */
async function removeUnused(before: Content, after: Content) {
  const files = (c: Content) => [...c.videos.flatMap((v) => [v.src, v.poster, v.preview]), ...c.sections.map((s) => s.media)];
  const keep = new Set(files(after));
  const gone = [...new Set(files(before))].filter((u) => !keep.has(u) && /^https:\/\/[\w.-]+\.blob\.vercel-storage\.com\/media\//.test(u));
  if (gone.length) await del(gone).catch((e) => console.error("Could not delete old files", e));
}

/** Bytes used in Blob storage. The free plan has 1 GB, so the admin page shows this. */
export async function storageUsed(): Promise<number | null> {
  if (!storageMode().startsWith("blob")) return null;
  let total = 0;
  let cursor: string | undefined;
  do {
    const page = await list({ limit: 1000, ...(cursor ? { cursor } : {}) });
    total += page.blobs.reduce((n, b) => n + b.size, 0);
    cursor = page.hasMore ? page.cursor : undefined;
  } while (cursor);
  return total;
}

const cached = unstable_cache(async () => (await readFresh()).content, [TAG], { tags: [TAG], revalidate: 3600 });

/** What visitors see. If storage is down the site still opens with the built-in content. */
export async function getPublicContent(): Promise<Content> {
  let content: Content;
  try {
    content = await cached();
  } catch (e) {
    console.error("Could not read saved content, showing the built-in copy", e);
    content = seedContent();
  }
  return { ...content, videos: content.videos.filter((v) => v.published), sections: content.sections.filter((s) => s.published) };
}
