import { upload, uploadPresigned } from "@vercel/blob/client";
import { MAX_VIDEO_BYTES, VIDEO_TYPES } from "@/lib/schema";
import type { StorageMode } from "@/lib/store";

export const slugify = (s: string) => s.toLowerCase().normalize("NFKD").replace(/[^a-z0-9]+/g, "-").replace(/^-+|-+$/g, "").slice(0, 70).replace(/-$/, "");

export const megabytes = (n: number) => `${(n / 1048576).toFixed(n < 10485760 ? 1 : 0)} MB`;

const once = (el: HTMLVideoElement, ok: string, ms = 20000) =>
  new Promise<void>((res, rej) => {
    const t = setTimeout(() => rej(new Error("This video took too long to open. Try an MP4 (H.264) file.")), ms);
    el.addEventListener(ok, () => { clearTimeout(t); res(); }, { once: true });
    el.addEventListener("error", () => { clearTimeout(t); rej(new Error("This browser can't play that file. Export it as MP4 (H.264) and try again.")); }, { once: true });
  });

/** Opens a chosen file in the browser, so its size and length never have to be typed. */
export async function openVideoFile(file: File) {
  if (!VIDEO_TYPES.includes(file.type)) throw new Error("Choose an MP4 or WebM video.");
  if (file.size > MAX_VIDEO_BYTES) throw new Error(`This file is ${megabytes(file.size)}. The limit is ${megabytes(MAX_VIDEO_BYTES)}.`);
  const el = document.createElement("video");
  Object.assign(el, { muted: true, playsInline: true, preload: "auto" });
  el.src = URL.createObjectURL(file);
  await once(el, "loadeddata");
  if (!el.videoWidth) throw new Error("Only the sound of this file can be played here. Export it as MP4 (H.264) and try again.");
  return el;
}

export async function grabFrame(el: HTMLVideoElement, at: number): Promise<Blob> {
  const seeked = once(el, "seeked");
  el.currentTime = Math.min(Math.max(at, 0.01), Math.max(0.02, el.duration - 0.05));
  await seeked;
  const scale = Math.min(1, 720 / Math.min(el.videoWidth, el.videoHeight));
  const c = document.createElement("canvas");
  c.width = Math.round(el.videoWidth * scale);
  c.height = Math.round(el.videoHeight * scale);
  c.getContext("2d")!.drawImage(el, 0, 0, c.width, c.height);
  const make = (type: string) => new Promise<Blob | null>((r) => c.toBlob(r, type, 0.82));
  let blob = await make("image/webp");
  if (blob?.type !== "image/webp") blob = await make("image/jpeg"); // Safari can't write WebP.
  if (!blob) throw new Error("Could not make a cover image from this video.");
  return blob;
}

const EXT: Record<string, string> = { "video/mp4": "mp4", "video/webm": "webm", "image/webp": "webp", "image/jpeg": "jpg", "image/png": "png" };

export async function sendFile(file: Blob, name: string, mode: StorageMode, onProgress?: (pct: number) => void): Promise<string> {
  const ext = EXT[file.type];
  if (!ext) throw new Error("Choose an MP4, WebM, JPG, PNG or WebP file.");
  const pathname = `media/${slugify(name) || "file"}.${ext}`;
  if (mode === "local") {
    const res = await fetch(`/api/admin/upload?name=${encodeURIComponent(pathname)}`, { method: "PUT", body: file });
    const data = (await res.json()) as { url?: string; error?: string };
    if (!data.url) throw new Error(data.error ?? "The upload failed.");
    onProgress?.(100);
    return data.url;
  }
  const options = {
    access: "public" as const, handleUploadUrl: "/api/admin/upload", contentType: file.type, multipart: file.size > 20 * 1048576,
    onUploadProgress: (p: { percentage: number }) => onProgress?.(p.percentage),
  };
  return (await (mode === "blob-oidc" ? uploadPresigned : upload)(pathname, file, options)).url;
}
