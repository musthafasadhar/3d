"use client";

import { useEffect, useRef, useState } from "react";
import type { Site, Video } from "@/lib/schema";
import type { Stage } from "@/lib/stage";
import { openVideo } from "./events";
import { WhatsAppIcon } from "./icons";

type Props = { site: Site; videos: Video[]; waLink: string };

export function Hero({ site, videos, waLink }: Props) {
  const canvas = useRef<HTMLCanvasElement>(null);
  const slot = useRef<HTMLDivElement>(null);
  const stage = useRef<Stage | null>(null);
  const current = useRef(0);
  const [index, setIndex] = useState(0);
  const [ready, setReady] = useState(false);
  const [paused, setPaused] = useState(false);

  useEffect(() => {
    const c = canvas.current, s = slot.current;
    const net = (navigator as Navigator & { connection?: { saveData?: boolean } }).connection;
    if (!c || !s || videos.length < 3 || net?.saveData) return;
    let dead = false;
    let idle = 0;
    let timer: ReturnType<typeof setTimeout> | undefined;
    const boot = async () => {
      try {
        const { Stage } = await import("@/lib/stage");
        if (dead) return;
        const made = new Stage({
          canvas: c, slot: s,
          items: videos.map((v) => ({ poster: v.poster, preview: v.preview || v.src })),
          calm: matchMedia("(prefers-reduced-motion: reduce)").matches,
          onChange: (i) => { current.current = i; setIndex(i); },
          onReady: () => setReady(true),
        });
        stage.current = made;
        await made.start();
      } catch {
        stage.current?.destroy();
        stage.current = null;
        setReady(false); // No WebGL: the flat posters stay in place.
      }
    };
    const later = () => {
      // Safari has no requestIdleCallback.
      if (typeof window.requestIdleCallback === "function") idle = window.requestIdleCallback(() => void boot(), { timeout: 1500 });
      else timer = setTimeout(() => void boot(), 200);
    };
    if (document.readyState === "complete") later();
    else window.addEventListener("load", later, { once: true });
    const open = () => { const v = videos[current.current]; if (v) openVideo(v.id); };
    s.addEventListener("stage-open", open);
    return () => {
      dead = true;
      window.removeEventListener("load", later);
      if (idle) window.cancelIdleCallback(idle);
      clearTimeout(timer);
      s.removeEventListener("stage-open", open);
      stage.current?.destroy();
      stage.current = null;
    };
  }, [videos]);

  const now = videos[index];
  return (
    <section className={`hero ${ready ? "is-ready" : ""}`} aria-label="Introduction">
      <canvas ref={canvas} className="hero-canvas" aria-hidden="true" />
      <div className="hero-copy">
        <h1>{site.headline}</h1>
        <p>{site.intro}</p>
        <div className="actions">
          <a className="btn btn-ink" href={waLink} target="_blank" rel="noopener"><WhatsAppIcon /> Send your video</a>
          <a className="btn btn-line" href="#course">Learn it for ₹{site.coursePrice}</a>
        </div>
      </div>
      <div className="stage">
        <div ref={slot} className="stage-slot">
          <div className="stage-flat" aria-hidden="true">
            {/* eslint-disable-next-line @next/next/no-img-element */}
            {videos.slice(0, 3).map((v) => <img key={v.id} src={v.poster} alt="" width={540} height={960} />)}
          </div>
        </div>
        {now && (
          <div className="stage-bar">
            <button type="button" className="stage-title" onClick={() => openVideo(now.id)}>
              <PlayGlyph /> <span>{now.title}</span>
            </button>
            {ready && (
              <div className="stage-keys">
                <button type="button" aria-label="Previous video" onClick={() => stage.current?.go(-1)}><Chevron flip /></button>
                <button type="button" aria-label={paused ? "Play the preview" : "Pause the preview"} onClick={() => { stage.current?.setPaused(!paused); setPaused(!paused); }}>
                  {paused ? <PlayGlyph /> : <svg viewBox="0 0 20 20" aria-hidden="true"><path d="M6 4h3v12H6zM11 4h3v12h-3z" fill="currentColor" /></svg>}
                </button>
                <button type="button" aria-label="Next video" onClick={() => stage.current?.go(1)}><Chevron /></button>
              </div>
            )}
          </div>
        )}
      </div>
    </section>
  );
}

const PlayGlyph = () => <svg viewBox="0 0 20 20" aria-hidden="true"><path d="M6 3.5v13l10.5-6.5z" fill="currentColor" /></svg>;
const Chevron = ({ flip = false }) => (
  <svg viewBox="0 0 20 20" aria-hidden="true" style={flip ? { transform: "scaleX(-1)" } : undefined}><path d="M7.5 4l6 6-6 6" fill="none" stroke="currentColor" strokeWidth="2.4" /></svg>
);
