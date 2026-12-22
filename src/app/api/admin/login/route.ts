import { NextResponse } from "next/server";
import { endSession, loginReady, passwordMatches, sameOrigin, startSession } from "@/lib/auth";

// Slows down guessing. Each server instance keeps its own count.
const attempts = new Map<string, { n: number; until: number }>();
const WINDOW = 15 * 60_000;

export async function POST(req: Request) {
  if (!sameOrigin(req)) return NextResponse.json({ error: "Request blocked" }, { status: 403 });
  if (!loginReady()) return NextResponse.json({ error: "Set ADMIN_PASSWORD (10 characters or more) in Vercel first" }, { status: 503 });
  const ip = req.headers.get("x-forwarded-for")?.split(",")[0]?.trim() ?? "local";
  const now = Date.now();
  if (attempts.size > 5000) attempts.clear();
  const a = attempts.get(ip);
  const entry = a && a.until > now ? a : { n: 0, until: now + WINDOW };
  if (entry.n >= 8) return NextResponse.json({ error: "Too many tries. Wait 15 minutes." }, { status: 429 });
  const body = (await req.json().catch(() => null)) as { password?: unknown } | null;
  if (typeof body?.password !== "string" || !passwordMatches(body.password)) {
    attempts.set(ip, { n: entry.n + 1, until: entry.until });
    await new Promise((r) => setTimeout(r, 600));
    return NextResponse.json({ error: "Wrong password" }, { status: 401 });
  }
  attempts.delete(ip);
  await startSession();
  return NextResponse.json({ ok: true });
}

export async function DELETE(req: Request) {
  if (!sameOrigin(req)) return NextResponse.json({ error: "Request blocked" }, { status: 403 });
  await endSession();
  return NextResponse.json({ ok: true });
}
