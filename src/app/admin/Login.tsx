"use client";

import { useState, type FormEvent } from "react";

export function Login() {
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  const submit = async (e: FormEvent) => {
    e.preventDefault();
    setBusy(true);
    setError("");
    try {
      const res = await fetch("/api/admin/login", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ password }) });
      if (res.ok) return location.reload();
      setError(((await res.json()) as { error: string }).error);
    } catch {
      setError("No connection. Check your internet and try again.");
    }
    setBusy(false);
  };

  return (
    <main className="ad-login">
      <h1>Admin</h1>
      <form onSubmit={submit}>
        <label>Password<input type="password" autoComplete="current-password" value={password} onChange={(e) => setPassword(e.target.value)} autoFocus required /></label>
        {error && <p className="ad-error" role="alert">{error}</p>}
        <button className="btn btn-ink" disabled={busy}>{busy ? "Signing in" : "Sign in"}</button>
      </form>
    </main>
  );
}
