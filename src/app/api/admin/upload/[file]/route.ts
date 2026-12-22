import { promises as fs } from "node:fs";
import path from "node:path";
import { storageMode } from "@/lib/store";

const TYPES: Record<string, string> = { ".mp4": "video/mp4", ".webm": "video/webm", ".webp": "image/webp", ".jpg": "image/jpeg", ".png": "image/png" };

/** Serves files uploaded while running on a computer. On Vercel, files come from Blob storage instead. */
export async function GET(_: Request, { params }: { params: Promise<{ file: string }> }) {
  const { file } = await params;
  const type = TYPES[path.extname(file)];
  if (storageMode() !== "local" || !type || !/^[\w-]+\.\w+$/.test(file)) return new Response("Not found", { status: 404 });
  try {
    const data = await fs.readFile(path.join(process.cwd(), ".local-data", "media", file));
    return new Response(new Uint8Array(data), { headers: { "Content-Type": type } });
  } catch {
    return new Response("Not found", { status: 404 });
  }
}
