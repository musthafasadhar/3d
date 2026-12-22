"use client";

import { useState } from "react";
import type { Client, Video } from "@/lib/schema";
import { filterClient } from "./events";

export function Clients({ clients, videos }: { clients: Client[]; videos: Video[] }) {
  const rows = clients.map((c) => ({ c, vids: videos.filter((v) => v.client === c.id) }));
  const [on, setOn] = useState(rows.find((r) => r.vids.length)?.c.id ?? "");
  const fan = (rows.find((r) => r.c.id === on)?.vids ?? []).filter((v) => v.height > v.width).slice(0, 4);

  return (
    <section className="clients wrap" id="clients" aria-labelledby="clients-h">
      <h2 id="clients-h">Who I've edited for</h2>
      <div className="clients-grid">
        <ul>
          {rows.map(({ c, vids }) => (
            <li key={c.id} className={on === c.id ? "on" : ""} onPointerEnter={(e) => e.pointerType === "mouse" && vids.length > 0 && setOn(c.id)}>
              <div>
                <h3>{c.name}</h3>
                <p>{c.what}{c.url && <>. <a className="text-link" href={c.url} target="_blank" rel="noopener">{c.url.replace(/^https:\/\/(www\.)?/, "").replace(/\/$/, "")}</a></>}</p>
              </div>
              {vids.length > 0 && (
                <button type="button" className="btn btn-line" onFocus={() => setOn(c.id)} onClick={() => filterClient(c.id)} aria-label={`See ${vids.length} videos for ${c.name}`}>
                  {vids.length} {vids.length === 1 ? "video" : "videos"}
                </button>
              )}
            </li>
          ))}
        </ul>
        <div className="fan" aria-hidden="true" key={on}>
          {/* eslint-disable-next-line @next/next/no-img-element */}
          {fan.map((v, i) => <img key={v.id} src={v.poster} alt="" width={540} height={960} loading="lazy" style={{ ["--i" as string]: i - (fan.length - 1) / 2 }} />)}
        </div>
      </div>
    </section>
  );
}
