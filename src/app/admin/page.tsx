import type { Metadata } from "next";
import { isAdmin, loginReady } from "@/lib/auth";
import { Admin } from "./Admin";
import { Login } from "./Login";
import "./admin.css";

export const metadata: Metadata = { title: "Admin", robots: { index: false, follow: false } };
export const dynamic = "force-dynamic";

export default async function AdminPage() {
  if (!loginReady()) {
    return (
      <main className="ad-login">
        <h1>Set your admin password</h1>
        <ol>
          <li>In Vercel, open this project, then Settings, then Environment Variables.</li>
          <li>Add <code>ADMIN_PASSWORD</code> with a password of 10 characters or more.</li>
          <li>Open Deployments and redeploy the latest one.</li>
        </ol>
      </main>
    );
  }
  return (await isAdmin()) ? <Admin /> : <Login />;
}
