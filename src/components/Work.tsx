"use client";

import { useCallback, useEffect, useMemo, useRef, useState, type PointerEvent } from "react";
import { clock, whatsapp } from "@/lib/links";
import type { Client, Video } from "@/lib/schema";
import { listen } from "./events";
import { WhatsAppIcon } from "./icons";

const FIRST = 12;

export function Work({ videos, clients, phone }: { videos: Video[]; clients: Client[]; phone: string }) {
  const [filter, setFilter] = useState("all");
  const [all, setAll] = useState(false);
  const [open, setOpen] = useState<string | null>(null);
  const names = useMemo(() => new Map(clients.map((c) => [c.id, c.name])), [clients]);
  const kinds = useMemo(() => [...new Set(videos.map((v) => v.kind))], [videos]);
  const withWork = clients.filter((c) => videos.some((v) => v.client === c.id));

  const list = videos.filter((v) => filter === "all" || (filter.startsWith("kind:") ? v.kind === filter.slice(5) : v.client === filter));
  const shown = all || filter !== "all" ? list : list.slice(0, FIRST);

  useEffect(() => listen("open-video", setOpen), []);
  useEffect(() => listen("filter-client", (id) => {
    setFilter(id);
    document.getElementById("work")?.scrollIntoView({ behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth" });
  }), []);

  const pool = open && list.some((v) => v.id === open) ? list : videos;
  const at = pool.findIndex((v) => v.id === open);

  return (
    <section className="work wrap" id="work" aria-labelledby="work-h">
      <div className="work-head">
        <h2 id="work-h">{videos.length} videos, all edited with Claude</h2>
        <label className="pick">
          <span>Show</span>
          <select value={filter} onChange={(e) => setFilter(e.target.value)}>
            <option value="all">Everything</option>
            <optgroup label="By client">{withWork.map((c) => <option key={c.id} value={c.id}>{c.name}</option>)}</optgroup>
            <optgroup label="By type">{kinds.map((k) => <option key={k} value={`kind:${k}`}>{k}</option>)}</optgroup>
          </select>
        </label>
      </div>
      <ul className="wall" aria-live="polite">
        {shown.map((v) => <Card key={v.id} v={v} client={names.get(v.client) ?? ""} onOpen={setOpen} />)}
      </ul>
      {shown.length < list.length && (
        <button type="button" className="btn btn-line more" onClick={() => setAll(true)}>Show all {list.length} videos</button>
      )}
      <Player
        video={at >= 0 ? pool[at]! : null}
        client={at >= 0 ? names.get(pool[at]!.client) ?? "" : ""}
        phone={phone}
        onClose={() => setOpen(null)}
        onStep={(d) => setOpen(pool[(at + d + pool.length) % pool.length]!.id)}
      />
    </section>
  );
}

function Card({ v, client, onOpen }: { v: Video; client: string; onOpen: (id: string) => void }) {
  const box = useRef<HTMLAnchorElement>(null);
  const [play, setPlay] = useState(false);
  const wide = v.width > v.height;

  // On phones there is no hover, so the card in the middle of the screen plays.
  useEffect(() => {
    const el = box.current;
    const net = (navigator as Navigator & { connection?: { saveData?: boolean } }).connection;
    if (!el || matchMedia("(hover: hover)").matches || matchMedia("(prefers-reduced-motion: reduce)").matches || net?.saveData) return;
    const io = new IntersectionObserver(([e]) => setPlay(!!e?.isIntersecting), { rootMargin: "-42% 0px -42% 0px" });
    io.observe(el);
    return () => io.disconnect();
  }, []);

  const tilt = (e: PointerEvent<HTMLAnchorElement>) => {
    if (e.pointerType === "touch") return;
    const r = e.currentTarget.getBoundingClientRect();
    e.currentTarget.style.setProperty("--rx", `${((e.clientY - r.top) / r.height - 0.5) * -9}deg`);
    e.currentTarget.style.setProperty("--ry", `${((e.clientX - r.left) / r.width - 0.5) * 13}deg`);
  };

  return (
    <li className={wide ? "card wide" : "card"}>
      <a
        ref={box} href={`/work/${v.id}`} className={play ? "slab on" : "slab"}
        onPointerEnter={(e) => e.pointerType === "mouse" && setPlay(true)}
        onPointerLeave={(e) => { if (e.pointerType === "mouse") setPlay(false); e.currentTarget.style.removeProperty("--rx"); e.currentTarget.style.removeProperty("--ry"); }}
        onPointerMove={tilt}
        onClick={(e) => { if (e.metaKey || e.ctrlKey || e.shiftKey) return; e.preventDefault(); onOpen(v.id); }}
      >
        <span className="slab-face" style={{ aspectRatio: `${v.width} / ${v.height}` }}>
          {/* eslint-disable-next-line @next/next/no-img-element */}
          <img src={v.poster} alt={`${v.title}, video for ${client}`} loading="lazy" decoding="async" width={v.width} height={v.height} />
          {play && <video src={v.preview || v.src} muted loop playsInline autoPlay aria-hidden="true" />}
        </span>
        <span className="card-text"><strong>{v.title}</strong><span>{client}, {clock(v.duration)}</span></span>
      </a>
    </li>
  );
}

function Player({ video, client, phone, onClose, onStep }: { video: Video | null; client: string; phone: string; onClose: () => void; onStep: (d: number) => void }) {
  const ref = useRef<HTMLDialogElement>(null);
  const close = useCallback(() => ref.current?.close(), []);
  const isOpen = video !== null;

  useEffect(() => {
    const d = ref.current;
    if (!d) return;
    if (isOpen && !d.open) { d.showModal(); document.documentElement.classList.add("locked"); }
    if (!isOpen) { if (d.open) d.close(); document.documentElement.classList.remove("locked"); }
  }, [isOpen]);
  useEffect(() => () => document.documentElement.classList.remove("locked"), []);

  return (
    <dialog
      ref={ref} className="player" aria-label={video?.title ?? "Video"} onClose={onClose}
      onClick={(e) => e.target === e.currentTarget && close()}
      onKeyDown={(e) => { if ((e.target as HTMLElement).tagName === "VIDEO") return; if (e.key === "ArrowRight") onStep(1); if (e.key === "ArrowLeft") onStep(-1); }}
    >
      {video && (
        <div className={video.width > video.height ? "player-in wide" : "player-in"}>
          <button type="button" className="player-x" onClick={close} aria-label="Close the video"><svg viewBox="0 0 20 20" aria-hidden="true"><path d="M4 4l12 12M16 4L4 16" stroke="currentColor" strokeWidth="2.6" /></svg></button>
          <video key={video.id} src={video.src} poster={video.poster} controls autoPlay playsInline style={{ aspectRatio: `${video.width} / ${video.height}` }} />
          <div className="player-side">
            <h2>{video.title}</h2>
            <p className="soft">{client}, {video.kind.toLowerCase()}, {clock(video.duration)}</p>
            <p>{video.summary}</p>
            {video.tags.length > 0 && <ul className="tags">{video.tags.map((t) => <li key={t}>{t}</li>)}</ul>}
            <a className="btn btn-ink" target="_blank" rel="noopener" href={whatsapp(phone, `Hi Sardhar, I want a video like "${video.title}".`)}><WhatsAppIcon /> Ask for one like this</a>
            {video.link && <a className="text-link" href={video.link} target="_blank" rel="noopener">Watch the original post</a>}
            <div className="player-nav">
              <button type="button" className="btn btn-line" onClick={() => onStep(-1)}>Previous</button>
              <button type="button" className="btn btn-line" onClick={() => onStep(1)}>Next</button>
            </div>
          </div>
        </div>
      )}
    </dialog>
  );
}
