import { NextResponse } from "next/server";
import { z } from "zod";
import { isAdmin, sameOrigin } from "@/lib/auth";
import { contentSchema } from "@/lib/schema";
import { ConflictError, readFresh, save, storageMode, storageUsed } from "@/lib/store";

export async function GET() {
  if (!(await isAdmin())) return NextResponse.json({ error: "Sign in again" }, { status: 401 });
  try {
    const [loaded, used] = await Promise.all([readFresh(), storageUsed().catch(() => null)]);
    return NextResponse.json({ ...loaded, mode: storageMode(), used }, { headers: { "Cache-Control": "no-store" } });
  } catch (e) {
    console.error(e);
    return NextResponse.json({ error: "Could not read the saved content. Check the Blob store in Vercel, then reload." }, { status: 502 });
  }
}

const body = z.object({ content: contentSchema, etag: z.string().nullable() });

export async function PUT(req: Request) {
  if (!sameOrigin(req)) return NextResponse.json({ error: "Request blocked" }, { status: 403 });
  if (!(await isAdmin())) return NextResponse.json({ error: "Sign in again" }, { status: 401 });
  if (storageMode() === "none") return NextResponse.json({ error: "Connect a Blob store in Vercel first" }, { status: 503 });
  const parsed = body.safeParse(await req.json().catch(() => null));
  if (!parsed.success) return NextResponse.json({ error: parsed.error.issues.slice(0, 3).map((i) => i.message).join(". ") }, { status: 400 });
  try {
    return NextResponse.json(await save(parsed.data.content, parsed.data.etag));
  } catch (e) {
    if (e instanceof ConflictError) return NextResponse.json({ error: "Someone saved from another tab or phone. Reload this page and make the change again." }, { status: 409 });
    console.error(e);
    return NextResponse.json({ error: "Saving failed. Your change is still on this screen, so try again." }, { status: 502 });
  }
}
