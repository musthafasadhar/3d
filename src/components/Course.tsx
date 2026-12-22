"use client";

import { useRef, type PointerEvent } from "react";
import qrcode from "qrcode-generator";
import { whatsapp } from "@/lib/links";
import type { Site } from "@/lib/schema";
import { HalftoneEdge, WhatsAppIcon } from "./icons";

export function Course({ site }: { site: Site }) {
  const join = whatsapp(site.whatsapp, `Hi Sardhar, I want to join the ₹${site.coursePrice} course: ${site.courseTitle}.`);
  return (
    <section className="course" id="course" aria-labelledby="course-h">
      <HalftoneEdge id="course" />
      <div className="course-in">
        <div className="wrap course-grid">
          <div>
            <h2 id="course-h">{site.courseTitle}</h2>
            <p className="lead">{site.courseIntro}</p>
            {site.coursePoints.length > 0 && <ul className="ticks">{site.coursePoints.map((p) => <li key={p}>{p}</li>)}</ul>}
            <p>{site.courseFormat}</p>
            <div className="actions"><a className="btn btn-ink" href={join} target="_blank" rel="noopener"><WhatsAppIcon /> Join for ₹{site.coursePrice}</a></div>
          </div>
          <div className="course-side">
            <Coin price={site.coursePrice} />
            {site.upiId && <Upi id={site.upiId} price={site.coursePrice} />}
          </div>
        </div>
      </div>
      <HalftoneEdge id="course" flip />
    </section>
  );
}

const LAYERS = 16;

function Coin({ price }: { price: number }) {
  const coin = useRef<HTMLDivElement>(null);
  const drag = useRef<{ x: number; at: number } | null>(null);
  const angle = useRef(-24);
  const turn = (deg: number, smooth: boolean) => {
    angle.current = deg;
    if (!coin.current) return;
    coin.current.style.transition = smooth ? "" : "none";
    coin.current.style.setProperty("--turn", `${deg}deg`);
  };
  const move = (e: PointerEvent) => { if (drag.current) turn(drag.current.at + (e.clientX - drag.current.x) * 0.8, false); };
  const drop = (e: PointerEvent) => {
    if (!drag.current) return;
    const dx = e.clientX - drag.current.x;
    drag.current = null;
    const base = Math.abs(dx) < 5 ? angle.current + 360 : angle.current + dx * 0.6;
    turn(Math.round((base + 24) / 180) * 180 - 24, true);
  };
  return (
    <div
      className="coin-box" role="img" aria-label={`The course costs ${price} rupees`}
      onPointerDown={(e) => { drag.current = { x: e.clientX, at: angle.current }; e.currentTarget.setPointerCapture(e.pointerId); }}
      onPointerMove={move} onPointerUp={drop} onPointerCancel={drop}
    >
      <div className="coin" ref={coin} aria-hidden="true">
        {Array.from({ length: LAYERS }, (_, i) => <i key={i} style={{ transform: `translateZ(${i - LAYERS / 2}px)` }} />)}
        <b className="heads">₹{price}</b>
        <b className="tails" lang="te">నేర్చుకోండి</b>
      </div>
    </div>
  );
}

function Upi({ id, price }: { id: string; price: number }) {
  const link = `upi://pay?${new URLSearchParams({ pa: id, pn: "Sardhar Musthafa", am: String(price), cu: "INR", tn: "Claude course" })}`.replace(/\+/g, "%20");
  const qr = qrcode(0, "M");
  qr.addData(link);
  qr.make();
  const n = qr.getModuleCount();
  let d = "";
  for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) if (qr.isDark(y, x)) d += `M${x} ${y}h1v1h-1z`;
  return (
    <div className="upi">
      <svg viewBox={`-2 -2 ${n + 4} ${n + 4}`} role="img" aria-label={`QR code to pay ${price} rupees by UPI`}><rect x="-2" y="-2" width={n + 4} height={n + 4} fill="#fff" /><path d={d} fill="#17142b" shapeRendering="crispEdges" /></svg>
      <p>Pay ₹{price} by UPI to <strong>{id}</strong>, then send the screenshot on WhatsApp. <a className="text-link" href={link}>Open UPI app</a></p>
    </div>
  );
}
