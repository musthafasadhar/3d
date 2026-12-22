import "server-only";
import { createHash, createHmac, timingSafeEqual } from "node:crypto";
import { cookies } from "next/headers";

const COOKIE = "admin_session";
const DAYS = 14;

const password = () => {
  const p = process.env.ADMIN_PASSWORD ?? "";
  return p.length >= 10 ? p : null;
};

export const loginReady = () => password() !== null;

const sha = (s: string) => createHash("sha256").update(s).digest();
const sign = (exp: string, p: string) => createHmac("sha256", sha(`session:${p}`)).update(exp).digest("hex");

export function passwordMatches(input: string): boolean {
  const p = password();
  return p !== null && timingSafeEqual(sha(input), sha(p));
}

export async function startSession() {
  const p = password();
  if (!p) return;
  const exp = String(Date.now() + DAYS * 864e5);
  (await cookies()).set(COOKIE, `${exp}.${sign(exp, p)}`, {
    httpOnly: true, sameSite: "strict", secure: process.env.NODE_ENV === "production", path: "/", maxAge: DAYS * 86400,
  });
}

export async function endSession() {
  (await cookies()).delete(COOKIE);
}

export async function isAdmin(): Promise<boolean> {
  const p = password();
  const value = (await cookies()).get(COOKIE)?.value;
  if (!p || !value) return false;
  const [exp = "", mac = ""] = value.split(".");
  const good = Buffer.from(sign(exp, p));
  const got = Buffer.from(mac);
  return good.length === got.length && timingSafeEqual(good, got) && Number(exp) > Date.now();
}

/** Blocks requests sent from other websites. */
export function sameOrigin(req: Request): boolean {
  const origin = req.headers.get("origin");
  if (!origin) return false;
  try {
    return new URL(origin).host === (req.headers.get("x-forwarded-host") ?? req.headers.get("host"));
  } catch {
    return false;
  }
}
