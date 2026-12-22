import { promises as fs } from "node:fs";
import path from "node:path";
import { issueSignedToken } from "@vercel/blob";
import { handleUpload, handleUploadPresigned, type HandleUploadBody, type HandleUploadPresignedBody } from "@vercel/blob/client";
import { NextResponse } from "next/server";
import { isAdmin, sameOrigin } from "@/lib/auth";
import { IMAGE_TYPES, MAX_VIDEO_BYTES, VIDEO_TYPES } from "@/lib/schema";
import { storageMode } from "@/lib/store";

const NAME = /^media\/[a-z0-9-]+\.(mp4|webm|webp|jpg|png)$/;
const limits = {
  allowedContentTypes: [...VIDEO_TYPES, ...IMAGE_TYPES],
  maximumSizeInBytes: MAX_VIDEO_BYTES,
};

function check(pathname: string) {
  if (!NAME.test(pathname)) throw new Error("File name not allowed");
}

/** The browser sends files straight to Blob storage. This route only hands out a short-lived permission. */
export async function POST(req: Request) {
  if (!sameOrigin(req)) return NextResponse.json({ error: "Request blocked" }, { status: 403 });
  if (!(await isAdmin())) return NextResponse.json({ error: "Sign in again" }, { status: 401 });
  const mode = storageMode();
  try {
    if (mode === "blob-token") {
      const body = (await req.json()) as HandleUploadBody;
      return NextResponse.json(
        await handleUpload({
          body,
          request: req,
          onBeforeGenerateToken: async (pathname) => {
            check(pathname);
            return { ...limits, addRandomSuffix: true, cacheControlMaxAge: 31536000 };
          },
        }),
      );
    }
    if (mode === "blob-oidc") {
      const body = (await req.json()) as HandleUploadPresignedBody;
      return NextResponse.json(
        await handleUploadPresigned({
          body,
          request: req,
          getSignedToken: async (pathname) => {
            check(pathname);
            const token = await issueSignedToken({ pathname, operations: ["put"], validUntil: Date.now() + 30 * 60_000, ...limits });
            return { token, urlOptions: { addRandomSuffix: true, cacheControlMaxAge: 31536000 } };
          },
        }),
      );
    }
    return NextResponse.json({ error: "Connect a Blob store in Vercel first" }, { status: 503 });
  } catch (e) {
    console.error(e);
    return NextResponse.json({ error: "The upload could not start" }, { status: 400 });
  }
}

/** Only used when the site runs on a computer. Saves into .local-data/media. */
export async function PUT(req: Request) {
  if (storageMode() !== "local") return NextResponse.json({ error: "Not available" }, { status: 404 });
  if (!sameOrigin(req)) return NextResponse.json({ error: "Request blocked" }, { status: 403 });
  if (!(await isAdmin())) return NextResponse.json({ error: "Sign in again" }, { status: 401 });
  const name = new URL(req.url).searchParams.get("name") ?? "";
  if (!NAME.test(name)) return NextResponse.json({ error: "File name not allowed" }, { status: 400 });
  const file = `${Date.now()}-${path.basename(name)}`;
  const dir = path.join(process.cwd(), ".local-data", "media");
  await fs.mkdir(dir, { recursive: true });
  await fs.writeFile(path.join(dir, file), Buffer.from(await req.arrayBuffer()));
  return NextResponse.json({ url: `/api/admin/upload/${file}` });
}
