"use client";

import { useEffect, useRef, useState } from "react";
import { HalftoneEdge } from "./icons";

type Step = [from: number, label: string];
const END = 180;

const CLAUDE: Step[] = [
  [0, "Watching your raw footage"],
  [5, "Cutting the silences and retakes"],
  [10, "Timing captions to every word"],
  [16, "Adding B-roll and motion graphics"],
  [22, "Placing music and sound effects"],
  [27, "Checking it once more"],
  [30, "Done. It's on your WhatsApp."],
  [50, "You posted it already"],
  [95, "You're replying to comments"],
  [145, "You're sending me the next one"],
];
const HUMAN: Step[] = [
  [0, "\u201cYes bro, starting now\u201d"],
  [12, "Looking for the charger"],
  [24, "Opening the laptop"],
  [31, "Software update, 2 GB"],
  [48, "Tea break"],
  [62, "Watching the raw footage"],
  [80, "Cutting the silences"],
  [100, "Finding the right song"],
  [122, "Typing captions, one by one"],
  [148, "Exporting, 12 percent"],
  [164, "Found a spelling mistake. Exporting again."],
  [180, "Sent final_FINAL_v7.mp4"],
];

const label = (steps: Step[], t: number) => (steps.filter(([f]) => f <= t).at(-1) ?? steps[0]!)[1];
const face = (m: number) => `${Math.floor(m / 60)}:${String(Math.floor(m % 60)).padStart(2, "0")}`;

export function Race() {
  const [t, setT] = useState(12);
  const box = useRef<HTMLElement>(null);
  const touched = useRef(false);

  // Plays once when it first comes into view. Any touch takes over.
  useEffect(() => {
    const el = box.current;
    if (!el || matchMedia("(prefers-reduced-motion: reduce)").matches) return;
    let raf = 0;
    const io = new IntersectionObserver(([e]) => {
      if (!e?.isIntersecting) return;
      io.disconnect();
      const from = performance.now();
      const tick = (now: number) => {
        if (touched.current) return;
        const k = Math.max(0, Math.min(1, (now - from) / 5200)); // a frame can be stamped before `from`
        setT(k * 62);
        if (k < 1) raf = requestAnimationFrame(tick);
      };
      raf = requestAnimationFrame(tick);
    }, { threshold: 0.45 });
    io.observe(el);
    return () => { io.disconnect(); cancelAnimationFrame(raf); };
  }, []);

  return (
    <section className="race" id="speed" ref={box} aria-labelledby="race-h">
      <HalftoneEdge id="race" />
      <div className="race-in">
        <div className="wrap">
          <div className="race-top">
            <h2 id="race-h">Drag the clock. See who finishes first.</h2>
            <p className="race-clock" aria-hidden="true">{face(t)}<small>hours</small></p>
          </div>
          <div className="timeline">
            <Track name="Me and Claude" steps={CLAUDE.slice(0, 7)} end={30} t={t} tone="a" status={label(CLAUDE, t)} />
            <Track name="Your human editor" steps={HUMAN.slice(0, 11)} end={END} t={t} tone="b" status={label(HUMAN, t)} />
            <div className="playhead" style={{ left: `${(t / END) * 100}%` }} aria-hidden="true" />
            <input
              type="range" min={0} max={END} step={1} value={Math.round(t)} aria-label="Minutes since you sent the video"
              aria-valuetext={`${Math.round(t)} minutes. Me and Claude: ${label(CLAUDE, t)}. Your human editor: ${label(HUMAN, t)}.`}
              onPointerDown={() => { touched.current = true; }} onKeyDown={() => { touched.current = true; }}
              onChange={(e) => { touched.current = true; setT(Number(e.target.value)); }}
            />
          </div>
          <div className="ruler" aria-hidden="true"><span>0</span><span>1 hour</span><span>2 hours</span><span>3 hours</span></div>
          <p className="race-note">A short reel needs at least 30 minutes with me. A human editor usually needs 2 to 3 hours. The tea break is a guess.</p>
        </div>
      </div>
      <HalftoneEdge id="race" flip />
    </section>
  );
}

function Track({ name, steps, end, t, tone, status }: { name: string; steps: Step[]; end: number; t: number; tone: string; status: string }) {
  return (
    <div className={`track ${tone}`}>
      <p className="track-name">{name}</p>
      <p className="track-now">{status}</p>
      <div className="lane" aria-hidden="true">
        {steps.filter(([from]) => from < end).map(([from], i, a) => {
          const to = a[i + 1]?.[0] ?? end;
          const done = Math.max(0, Math.min(1, (t - from) / (to - from)));
          return <span key={from} className="clip" style={{ left: `${(from / END) * 100}%`, width: `${((to - from) / END) * 100}%` }}><i style={{ transform: `scaleX(${done})` }} /></span>;
        })}
      </div>
    </div>
  );
}
