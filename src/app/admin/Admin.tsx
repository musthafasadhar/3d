"use client";

import { useCallback, useEffect, useRef, useState, type ReactNode } from "react";
import type { Client, Content, ExtraSection, Site, Video } from "@/lib/schema";
import type { StorageMode } from "@/lib/store";
import { grabFrame, megabytes, openVideoFile, sendFile, slugify } from "./media";

type State = { content: Content; etag: string | null };
type Save = (next: Content, done: string) => Promise<boolean>;
const TABS = ["Videos", "Clients", "Extra sections", "Site text"] as const;
const LIMIT = 1024 ** 3;

export function Admin() {
  const [state, setState] = useState<State | null>(null);
  const [mode, setMode] = useState<StorageMode>("local");
  const [used, setUsed] = useState<number | null>(null);
  const [tab, setTab] = useState<(typeof TABS)[number]>("Videos");
  const [note, setNote] = useState<{ ok: boolean; text: string } | null>(null);
  const [busy, setBusy] = useState(false);

  const load = useCallback(async () => {
    try {
      const res = await fetch("/api/admin/content", { cache: "no-store" });
      if (res.status === 401) return location.reload();
      const data = (await res.json()) as State & { mode: StorageMode; used: number | null; error?: string };
      if (!res.ok) return setNote({ ok: false, text: data.error ?? "Could not load the content." });
      setState({ content: data.content, etag: data.etag });
      setMode(data.mode);
      setUsed(data.used);
    } catch {
      setNote({ ok: false, text: "No connection. Check your internet and reload." });
    }
  }, []);
  useEffect(() => { void load(); }, [load]);
  useEffect(() => { if (!note?.ok) return; const t = setTimeout(() => setNote(null), 4000); return () => clearTimeout(t); }, [note]);

  const save: Save = async (next, done) => {
    if (!state) return false;
    setBusy(true);
    try {
      const res = await fetch("/api/admin/content", { method: "PUT", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ content: next, etag: state.etag }) });
      const data = (await res.json()) as State & { error?: string };
      if (!res.ok) { setNote({ ok: false, text: data.error ?? "Saving failed." }); return false; }
      setState({ content: data.content, etag: data.etag });
      setNote({ ok: true, text: done });
      return true;
    } catch {
      setNote({ ok: false, text: "No connection, so nothing was saved. Try again." });
      return false;
    } finally {
      setBusy(false);
    }
  };

  const signOut = async () => { await fetch("/api/admin/login", { method: "DELETE" }); location.reload(); };

  return (
    <div className="ad">
      <header className="ad-top">
        <strong>Admin</strong>
        <nav>{TABS.map((t) => <button key={t} type="button" aria-current={t === tab ? "page" : undefined} onClick={() => setTab(t)}>{t}</button>)}</nav>
        <span className="ad-out"><a href="/" target="_blank">View site</a><button type="button" onClick={signOut}>Sign out</button></span>
      </header>
      {mode === "none" && (
        <div className="ad-warn" role="alert">
          <strong>Saving is off until you connect storage.</strong> In Vercel, open this project, then Storage, create a Blob store with public access, connect it to the project and redeploy.
        </div>
      )}
      <main className="ad-main">
        {!state ? <p>{note ? "" : "Loading your content"}</p> : (
          <fieldset disabled={busy || mode === "none"}>
            {tab === "Videos" && <Videos content={state.content} save={save} mode={mode} used={used} onUploaded={(n) => setUsed((u) => (u === null ? u : u + n))} />}
            {tab === "Clients" && <Clients content={state.content} save={save} />}
            {tab === "Extra sections" && <Sections content={state.content} save={save} mode={mode} />}
            {tab === "Site text" && <SiteText key={state.content.version} content={state.content} save={save} />}
          </fieldset>
        )}
      </main>
      {note && <div className={note.ok ? "ad-note ok" : "ad-note bad"} role="status">{note.text}<button type="button" onClick={() => setNote(null)}>Close</button></div>}
    </div>
  );
}

const Field = ({ label, hint, children }: { label: string; hint?: string; children: ReactNode }) => <label className="ad-field"><span>{label}</span>{children}{hint && <small>{hint}</small>}</label>;

const swap = <T,>(list: T[], a: number, b: number) => { const n = [...list]; [n[a], n[b]] = [n[b]!, n[a]!]; return n; };
const freeId = (base: string, taken: string[]) => { let id = base || "item"; for (let n = 2; taken.includes(id); n++) id = `${base || "item"}-${n}`; return id; };

/* Videos */

function Videos({ content, save, mode, used, onUploaded }: { content: Content; save: Save; mode: StorageMode; used: number | null; onUploaded: (bytes: number) => void }) {
  const [edit, setEdit] = useState<string | null>(null);
  const [q, setQ] = useState("");
  const { videos, clients } = content;
  const put = (next: Video[], done: string) => save({ ...content, videos: next }, done);
  const patch = (id: string, p: Partial<Video>, done: string) => put(videos.map((v) => (v.id === id ? { ...v, ...p } : v)), done);
  const find = q.trim().toLowerCase();
  const list = videos.filter((v) => !find || `${v.title} ${clients.find((c) => c.id === v.client)?.name}`.toLowerCase().includes(find));

  if (edit) {
    const old = videos.find((v) => v.id === edit) ?? null;
    return (
      <VideoForm
        key={edit} old={old} clients={clients} kinds={[...new Set(videos.map((v) => v.kind))]} mode={mode} onUploaded={onUploaded} onCancel={() => setEdit(null)}
        onSave={async (v) => {
          const ready = old ? v : { ...v, id: freeId(slugify(v.title), videos.map((x) => x.id)) };
          const ok = await put(old ? videos.map((x) => (x.id === old.id ? ready : x)) : [ready, ...videos], !ready.published ? "Saved as hidden" : old ? "Saved. The site is updated." : "Published. It's on the site now.");
          if (ok) setEdit(null);
          return ok;
        }}
      />
    );
  }

  return (
    <>
      <div className="ad-head">
        <h1>Videos</h1>
        <button type="button" className="btn btn-ink" onClick={() => setEdit("new")}>Add a video</button>
      </div>
      <p className="ad-sub">
        {videos.filter((v) => v.published).length} on the site, {videos.filter((v) => !v.published).length} hidden. The order here is the order on the site.
        {used !== null && <> Uploads use {megabytes(used)} of the free {megabytes(LIMIT)}.</>}
      </p>
      {used !== null && used > LIMIT * 0.8 && <p className="ad-error">Storage is almost full. Delete old videos or upload smaller files, because Vercel pauses storage when the free limit is passed.</p>}
      <input type="search" className="ad-search" placeholder="Search videos" aria-label="Search videos" value={q} onChange={(e) => setQ(e.target.value)} />
      <ul className="ad-list">
        {list.map((v) => {
          const i = videos.indexOf(v);
          return (
            <li key={v.id} className={v.published ? "" : "hidden"}>
              {/* eslint-disable-next-line @next/next/no-img-element */}
              <img src={v.poster} alt="" loading="lazy" />
              <div>
                <strong>{v.title}</strong>
                <span>{clients.find((c) => c.id === v.client)?.name}{v.published ? "" : ", hidden"}{v.featured ? ", in the 3D opening" : ""}</span>
                <div className="ad-acts">
                  <button type="button" onClick={() => setEdit(v.id)}>Edit</button>
                  <button type="button" onClick={() => patch(v.id, { published: !v.published }, v.published ? "Hidden from the site" : "On the site now")}>{v.published ? "Hide" : "Show"}</button>
                  <button type="button" disabled={i === 0 || !!find} aria-label={`Move ${v.title} up`} onClick={() => put(swap(videos, i, i - 1), "Order saved")}>Up</button>
                  <button type="button" disabled={i === videos.length - 1 || !!find} aria-label={`Move ${v.title} down`} onClick={() => put(swap(videos, i, i + 1), "Order saved")}>Down</button>
                  <button type="button" className="danger" onClick={() => confirm(`Delete "${v.title}"? This can't be undone.`) && put(videos.filter((x) => x.id !== v.id), "Deleted")}>Delete</button>
                </div>
              </div>
            </li>
          );
        })}
      </ul>
      {list.length === 0 && <p>{find ? "No video matches that search." : "No videos yet. Add your first one."}</p>}
    </>
  );
}

const EMPTY: Video = { id: "new", title: "", client: "", kind: "Reel", summary: "", tags: [], src: "", preview: "", poster: "", width: 1080, height: 1920, duration: 0, featured: false, published: true, link: "" };

function VideoForm({ old, clients, kinds, mode, onUploaded, onSave, onCancel }: { old: Video | null; clients: Client[]; kinds: string[]; mode: StorageMode; onUploaded: (b: number) => void; onSave: (v: Video) => Promise<boolean>; onCancel: () => void }) {
  const [v, setV] = useState<Video>(old ?? EMPTY);
  const [tags, setTags] = useState(v.tags.join(", "));
  const [file, setFile] = useState<File | null>(null);
  const [frame, setFrame] = useState<{ blob: Blob; url: string } | null>(null);
  const [at, setAt] = useState(1);
  const [step, setStep] = useState("");
  const [error, setError] = useState("");
  const el = useRef<HTMLVideoElement | null>(null);
  const queue = useRef<Promise<void>>(Promise.resolve());
  const wanted = useRef(1);
  const set = <K extends keyof Video>(k: K, val: Video[K]) => setV((x) => ({ ...x, [k]: val }));
  useEffect(() => () => { if (el.current) URL.revokeObjectURL(el.current.src); }, []);

  // One seek at a time. While the slider moves, only the newest position is drawn.
  const cover = (t: number) => {
    setAt(t);
    wanted.current = t;
    queue.current = queue.current.then(async () => {
      if (!el.current || wanted.current !== t) return;
      try {
        const blob = await grabFrame(el.current, t);
        setFrame((f) => { if (f) URL.revokeObjectURL(f.url); return { blob, url: URL.createObjectURL(blob) }; });
      } catch (e) { setError((e as Error).message); }
    });
  };

  const choose = async (f: File | undefined) => {
    if (!f) return;
    setError("");
    setStep("Opening the video");
    try {
      const video = await openVideoFile(f);
      if (el.current) URL.revokeObjectURL(el.current.src);
      el.current = video;
      setFile(f);
      setV((x) => ({ ...x, width: video.videoWidth, height: video.videoHeight, duration: Math.round(video.duration) || 0 }));
      cover(Math.min(1.5, video.duration / 3));
    } catch (e) { setError((e as Error).message); }
    setStep("");
  };

  const submit = async () => {
    setError("");
    if (!v.title.trim()) return setError("Give the video a title.");
    if (!v.client) return setError("Choose a client. You can add a new one in the Clients tab.");
    if (!file && !v.src) return setError("Choose a video file.");
    try {
      await queue.current;
      const next: Video = { ...v, tags: tags.split(",").map((t) => t.trim()).filter(Boolean).slice(0, 8) };
      if (file) {
        if (!frame) return setError("The cover image isn't ready yet. Try again in a second.");
        setStep("Uploading the cover");
        next.poster = await sendFile(frame.blob, `${v.title}-cover`, mode);
        next.src = await sendFile(file, v.title, mode, (p) => setStep(`Uploading the video, ${Math.round(p)}%`));
        next.preview = "";
        onUploaded(file.size + frame.blob.size);
      }
      setStep("Publishing");
      if (await onSave(next)) return;
      // Keep the finished upload, so a second try doesn't send it again.
      setV(next);
      setFile(null);
    } catch (e) {
      setError(`Upload stopped. ${(e as Error).message}`);
    }
    setStep("");
  };

  const picture = frame?.url ?? v.poster;
  return (
    <div className="ad-form">
      <div className="ad-head"><h1>{old ? "Edit video" : "Add a video"}</h1></div>
      <div className="ad-two">
        <div className="ad-file">
          {/* eslint-disable-next-line @next/next/no-img-element */}
          {picture ? <img src={picture} alt="Cover" /> : <div className="ad-blank">The cover appears here</div>}
          {file && <Field label="Cover image" hint="Slide to choose the frame people see first."><input type="range" min={0} max={Math.max(1, v.duration)} step={0.1} value={at} onChange={(e) => cover(Number(e.target.value))} /></Field>}
          <label className="btn btn-line">{v.src || file ? "Choose another file" : "Choose the video"}<input type="file" accept="video/mp4,video/webm" hidden onChange={(e) => void choose(e.target.files?.[0])} /></label>
          {file && <small>{file.name}, {megabytes(file.size)}, {v.width} by {v.height}</small>}
          {file && file.size > 25 * 1048576 && <small className="ad-error">This file is large, so it opens slowly on phones. Ask Claude to compress it to under 10 MB for the web.</small>}
        </div>
        <div>
          <Field label="Title"><input value={v.title} maxLength={120} onChange={(e) => set("title", e.target.value)} /></Field>
          <Field label="Client"><select value={v.client} onChange={(e) => set("client", e.target.value)}><option value="">Choose a client</option>{clients.map((c) => <option key={c.id} value={c.id}>{c.name}</option>)}</select></Field>
          <Field label="Type" hint="Reel, Event promo, Motion graphics, or your own."><input value={v.kind} list="kinds" maxLength={40} onChange={(e) => set("kind", e.target.value)} /></Field>
          <datalist id="kinds">{kinds.map((k) => <option key={k} value={k} />)}</datalist>
          <Field label="What's in it?" hint="One or two sentences. Google reads this too."><textarea rows={3} maxLength={600} value={v.summary} onChange={(e) => set("summary", e.target.value)} /></Field>
          <Field label="Tags" hint="Separate with commas: Captions, B-roll, Telugu"><input value={tags} onChange={(e) => setTags(e.target.value)} /></Field>
          <Field label="Instagram or YouTube link" hint="You can leave this empty."><input type="url" value={v.link} placeholder="https://" onChange={(e) => set("link", e.target.value.trim())} /></Field>
          <label className="ad-check"><input type="checkbox" checked={v.featured} onChange={(e) => set("featured", e.target.checked)} /> Show in the 3D opening (vertical videos, first 9)</label>
          <label className="ad-check"><input type="checkbox" checked={v.published} onChange={(e) => set("published", e.target.checked)} /> Show on the site</label>
        </div>
      </div>
      {error && <p className="ad-error" role="alert">{error}</p>}
      <div className="actions">
        <button type="button" className="btn btn-ink" disabled={!!step} onClick={() => void submit()}>{step || (old ? "Save changes" : v.published ? "Publish video" : "Save as hidden")}</button>
        <button type="button" className="btn btn-line" disabled={!!step} onClick={onCancel}>Cancel</button>
      </div>
    </div>
  );
}

/* Clients */

function Clients({ content, save }: { content: Content; save: Save }) {
  const [draft, setDraft] = useState<Client | null>(null);
  const { clients, videos } = content;
  const put = (next: Client[], done: string) => save({ ...content, clients: next }, done);
  const isNew = draft?.id === "";
  const submit = async () => {
    if (!draft) return;
    const ready = isNew ? { ...draft, id: freeId(slugify(draft.name) || "client", clients.map((c) => c.id)) } : draft;
    if (await put(isNew ? [...clients, ready] : clients.map((c) => (c.id === ready.id ? ready : c)), isNew ? "Client added" : "Client saved")) setDraft(null);
  };
  return (
    <>
      <div className="ad-head"><h1>Clients</h1><button type="button" className="btn btn-ink" onClick={() => setDraft({ id: "", name: "", what: "", url: "" })}>Add a client</button></div>
      {draft && (
        <div className="ad-card">
          <Field label="Name"><input value={draft.name} autoFocus maxLength={80} onChange={(e) => setDraft({ ...draft, name: e.target.value })} /></Field>
          <Field label="What they do"><input value={draft.what} maxLength={120} onChange={(e) => setDraft({ ...draft, what: e.target.value })} /></Field>
          <Field label="Website or Instagram link" hint="You can leave this empty."><input type="url" placeholder="https://" value={draft.url} onChange={(e) => setDraft({ ...draft, url: e.target.value.trim() })} /></Field>
          <div className="actions"><button type="button" className="btn btn-ink" onClick={() => void submit()}>{isNew ? "Add client" : "Save client"}</button><button type="button" className="btn btn-line" onClick={() => setDraft(null)}>Cancel</button></div>
        </div>
      )}
      <ul className="ad-list plain">
        {clients.map((c, i) => {
          const n = videos.filter((v) => v.client === c.id).length;
          return (
            <li key={c.id}><div>
              <strong>{c.name}</strong><span>{c.what}{c.what && ", "}{n} {n === 1 ? "video" : "videos"}</span>
              <div className="ad-acts">
                <button type="button" onClick={() => { setDraft(c); scrollTo({ top: 0 }); }}>Edit</button>
                <button type="button" disabled={i === 0} aria-label={`Move ${c.name} up`} onClick={() => put(swap(clients, i, i - 1), "Order saved")}>Up</button>
                <button type="button" disabled={i === clients.length - 1} aria-label={`Move ${c.name} down`} onClick={() => put(swap(clients, i, i + 1), "Order saved")}>Down</button>
                <button type="button" className="danger" disabled={n > 0} title={n > 0 ? "Move or delete this client's videos first" : undefined} onClick={() => confirm(`Delete ${c.name}?`) && put(clients.filter((x) => x.id !== c.id), "Deleted")}>Delete</button>
              </div>
            </div></li>
          );
        })}
      </ul>
    </>
  );
}

/* Extra sections */

const RESERVED = ["main", "work", "speed", "order", "course", "clients", "about", "questions"];

function Sections({ content, save, mode }: { content: Content; save: Save; mode: StorageMode }) {
  const [draft, setDraft] = useState<ExtraSection | null>(null);
  const [step, setStep] = useState("");
  const [error, setError] = useState("");
  const { sections } = content;
  const put = (next: ExtraSection[], done: string) => save({ ...content, sections: next }, done);
  const isNew = draft?.id === "";
  const submit = async () => {
    if (!draft) return;
    const ready = isNew ? { ...draft, id: freeId(slugify(draft.title), [...RESERVED, ...sections.map((s) => s.id)]) } : draft;
    if (await put(isNew ? [...sections, ready] : sections.map((s) => (s.id === ready.id ? ready : s)), "Section saved. The site is updated.")) setDraft(null);
  };
  const attach = async (f: File | undefined) => {
    if (!f || !draft) return;
    setError("");
    try {
      if (f.type.startsWith("video/")) await openVideoFile(f);
      const url = await sendFile(f, draft.title || "section", mode, (p) => setStep(`Uploading, ${Math.round(p)}%`));
      setDraft((d) => d && { ...d, media: url, mediaType: f.type.startsWith("video/") ? "video" : "image" });
    } catch (e) { setError((e as Error).message); }
    setStep("");
  };
  return (
    <>
      <div className="ad-head"><h1>Extra sections</h1><button type="button" className="btn btn-ink" onClick={() => setDraft({ id: "", title: "", body: "", media: "", mediaType: "none", buttonLabel: "", buttonUrl: "", published: true })}>Add a section</button></div>
      <p className="ad-sub">Use these for anything new: an offer, a client review, a workshop, a new service. They appear after your clients.</p>
      {draft && (
        <div className="ad-card">
          <Field label="Title"><input value={draft.title} autoFocus maxLength={120} onChange={(e) => setDraft({ ...draft, title: e.target.value })} /></Field>
          <Field label="Text" hint="Leave an empty line between paragraphs."><textarea rows={5} maxLength={4000} value={draft.body} onChange={(e) => setDraft({ ...draft, body: e.target.value })} /></Field>
          <label className="btn btn-line">{step || (draft.media ? "Change the picture or video" : "Add a picture or video")}<input type="file" hidden accept="image/webp,image/jpeg,image/png,video/mp4,video/webm" onChange={(e) => void attach(e.target.files?.[0])} /></label>
          {draft.media && <p className="ad-sub">A {draft.mediaType} is attached. <button type="button" className="ad-link" onClick={() => setDraft({ ...draft, media: "", mediaType: "none" })}>Remove it</button></p>}
          <Field label="Button text"><input value={draft.buttonLabel} maxLength={60} onChange={(e) => setDraft({ ...draft, buttonLabel: e.target.value })} /></Field>
          <Field label="Button link"><input type="url" placeholder="https://" value={draft.buttonUrl} onChange={(e) => setDraft({ ...draft, buttonUrl: e.target.value.trim() })} /></Field>
          <label className="ad-check"><input type="checkbox" checked={draft.published} onChange={(e) => setDraft({ ...draft, published: e.target.checked })} /> Show on the site</label>
          {error && <p className="ad-error" role="alert">{error}</p>}
          <div className="actions"><button type="button" className="btn btn-ink" disabled={!!step} onClick={() => void submit()}>Save section</button><button type="button" className="btn btn-line" onClick={() => setDraft(null)}>Cancel</button></div>
        </div>
      )}
      <ul className="ad-list plain">
        {sections.map((s, i) => (
          <li key={s.id} className={s.published ? "" : "hidden"}><div>
            <strong>{s.title}</strong><span>{s.published ? "On the site" : "Hidden"}</span>
            <div className="ad-acts">
              <button type="button" onClick={() => { setDraft(s); scrollTo({ top: 0 }); }}>Edit</button>
              <button type="button" disabled={i === 0} aria-label={`Move ${s.title} up`} onClick={() => put(swap(sections, i, i - 1), "Order saved")}>Up</button>
              <button type="button" className="danger" onClick={() => confirm(`Delete "${s.title}"?`) && put(sections.filter((x) => x.id !== s.id), "Deleted")}>Delete</button>
            </div>
          </div></li>
        ))}
      </ul>
      {sections.length === 0 && !draft && <p>No extra sections yet.</p>}
    </>
  );
}

/* Site text */

function SiteText({ content, save }: { content: Content; save: Save }) {
  const [s, setS] = useState<Site>(content.site);
  const [points, setPoints] = useState(content.site.coursePoints.join("\n"));
  const set = <K extends keyof Site>(k: K, val: Site[K]) => setS((x) => ({ ...x, [k]: val }));
  const text = (k: "headline" | "intro" | "email" | "editPrice" | "courseTitle" | "courseIntro" | "courseFormat" | "about", label: string, rows = 1, hint?: string) => (
    <Field label={label} {...(hint ? { hint } : {})}>{rows > 1 ? <textarea rows={rows} value={s[k]} onChange={(e) => set(k, e.target.value)} /> : <input value={s[k]} onChange={(e) => set(k, e.target.value)} />}</Field>
  );
  const submit = () => save({ ...content, site: { ...s, coursePoints: points.split("\n").map((p) => p.trim()).filter(Boolean) } }, "Saved. The site is updated.");
  return (
    <div className="ad-form">
      <div className="ad-head"><h1>Site text</h1></div>
      <h2>Opening</h2>
      {text("headline", "Headline", 2)}
      {text("intro", "Text under the headline", 3)}
      <h2>Contact</h2>
      <Field label="WhatsApp number" hint="With 91 in front."><input inputMode="tel" value={s.whatsapp} onChange={(e) => set("whatsapp", e.target.value.replace(/\D/g, ""))} /></Field>
      {text("email", "Email")}
      <Field label="Instagram username"><input value={s.instagram} onChange={(e) => set("instagram", e.target.value.replace(/^@/, "").trim())} /></Field>
      <h2>Editing service</h2>
      {text("editPrice", "Price to show", 1, "For example: ₹500 per reel. Leave empty to tell people on WhatsApp.")}
      <h2>Course</h2>
      {text("courseTitle", "Course name")}
      <Field label="Price in rupees"><input type="number" min={1} value={s.coursePrice || ""} onChange={(e) => set("coursePrice", Math.round(Number(e.target.value)))} /></Field>
      {text("courseIntro", "About the course", 3)}
      <Field label="What people learn" hint="One point on each line."><textarea rows={5} value={points} onChange={(e) => setPoints(e.target.value)} /></Field>
      {text("courseFormat", "How the lessons are delivered", 2)}
      <Field label="Your UPI ID" hint="Add it and a payment QR code appears next to the coin."><input value={s.upiId} placeholder="name@okaxis" onChange={(e) => set("upiId", e.target.value.trim())} /></Field>
      <h2>About you</h2>
      {text("about", "About", 5)}
      <h2>Questions and answers</h2>
      {s.faqs.map((f, i) => (
        <div className="ad-card" key={i}>
          <Field label="Question"><input value={f.q} onChange={(e) => set("faqs", s.faqs.map((x, k) => (k === i ? { ...x, q: e.target.value } : x)))} /></Field>
          <Field label="Answer"><textarea rows={3} value={f.a} onChange={(e) => set("faqs", s.faqs.map((x, k) => (k === i ? { ...x, a: e.target.value } : x)))} /></Field>
          <button type="button" className="ad-link" onClick={() => set("faqs", s.faqs.filter((_, k) => k !== i))}>Remove this question</button>
        </div>
      ))}
      <button type="button" className="btn btn-line" onClick={() => set("faqs", [...s.faqs, { q: "", a: "" }])}>Add a question</button>
      <div className="ad-stick"><button type="button" className="btn btn-ink" onClick={() => void submit()}>Save changes</button></div>
    </div>
  );
}
