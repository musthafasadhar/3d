"use client";

import { useState } from "react";
import { prettyPhone, whatsapp } from "@/lib/links";
import { WhatsAppIcon } from "./icons";

const KINDS = ["Instagram reel", "Ad or promo", "Event invitation", "Product or app video", "Something else"];

export function Order({ phone, price }: { phone: string; price: string }) {
  const [f, setF] = useState({ name: "", kind: KINDS[0]!, length: "", captions: "English", link: "", notes: "" });
  const set = (k: keyof typeof f) => (e: { target: { value: string } }) => setF({ ...f, [k]: e.target.value });

  const message = [
    `Hi Sardhar${f.name.trim() ? `, I'm ${f.name.trim()}` : ""}. I want a video edited.`,
    `Type: ${f.kind}`,
    f.length.trim() && `Raw footage: ${f.length.trim()}`,
    `Captions: ${f.captions}`,
    f.link.trim() && `Footage link: ${f.link.trim()}`,
    f.notes.trim() && `Notes: ${f.notes.trim()}`,
  ].filter(Boolean).join("\n");

  return (
    <section className="order wrap" id="order" aria-labelledby="order-h">
      <div className="order-copy">
        <h2 id="order-h">You send it raw. You get it back finished.</h2>
        <ol>
          <li><strong>Send the raw video</strong><span>A Google Drive link, or the file itself on WhatsApp. Shot on a phone is fine.</span></li>
          <li><strong>I edit it with Claude</strong><span>Trimming, captions, B-roll, motion graphics, colour and sound.</span></li>
          <li><strong>You get the finished file</strong><span>On WhatsApp, in the right size for Reels or YouTube.</span></li>
        </ol>
        <p className="price">{price ? <>Price: <strong>{price}</strong></> : "I tell you the price and the time before I start."}</p>
      </div>
      <form className="order-form" onSubmit={(e) => { e.preventDefault(); window.open(whatsapp(phone, message), "_blank", "noopener"); }}>
        <label>Your name<input value={f.name} onChange={set("name")} autoComplete="name" maxLength={60} /></label>
        <label>What are we making?<select value={f.kind} onChange={set("kind")}>{KINDS.map((k) => <option key={k}>{k}</option>)}</select></label>
        <label>How long is the raw video?<input value={f.length} onChange={set("length")} placeholder="About 3 minutes" maxLength={60} /></label>
        <label>Captions<select value={f.captions} onChange={set("captions")}><option>English</option><option>Telugu in English letters</option><option>Both</option><option>No captions</option><option>Another language</option></select></label>
        <label className="full">Link to the footage, if you have one<input type="url" value={f.link} onChange={set("link")} placeholder="https://drive.google.com/..." maxLength={400} /></label>
        <label className="full">Anything I should know?<textarea rows={2} value={f.notes} onChange={set("notes")} maxLength={600} placeholder="A reel you like, your brand colours, the date you need it" /></label>
        <div className="full bubble-wrap">
          <p id="bubble-l">This is the message you'll send to {prettyPhone(phone)}</p>
          <output className="bubble" aria-labelledby="bubble-l">{message}</output>
        </div>
        <button className="btn btn-ink full" type="submit"><WhatsAppIcon /> Open in WhatsApp</button>
      </form>
    </section>
  );
}
