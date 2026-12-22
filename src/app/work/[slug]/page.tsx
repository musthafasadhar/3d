import type { Metadata } from "next";
import Link from "next/link";
import { notFound } from "next/navigation";
import { WhatsAppIcon } from "@/components/icons";
import { Footer, Header } from "@/components/Shell";
import { absolute, clock, isoDuration, jsonLd, whatsapp } from "@/lib/links";
import { getPublicContent } from "@/lib/store";

type Props = { params: Promise<{ slug: string }> };

export async function generateStaticParams() {
  return (await getPublicContent()).videos.map((v) => ({ slug: v.id }));
}

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const { slug } = await params;
  const { videos, clients } = await getPublicContent();
  const v = videos.find((x) => x.id === slug);
  if (!v) return {};
  const client = clients.find((c) => c.id === v.client)?.name ?? "";
  const description = `${v.summary} Edited with Claude by Sardhar Musthafa for ${client}.`;
  return {
    title: v.title, description, alternates: { canonical: `/work/${v.id}` },
    openGraph: { type: "video.other", title: v.title, description, url: `/work/${v.id}`, images: [v.poster], videos: [{ url: absolute(v.src), width: v.width, height: v.height, type: "video/mp4" }] },
  };
}

export default async function WorkPage({ params }: Props) {
  const { slug } = await params;
  const { videos, clients, site } = await getPublicContent();
  const v = videos.find((x) => x.id === slug);
  if (!v) notFound();
  const client = clients.find((c) => c.id === v.client)?.name ?? "";
  const more = [...videos.filter((x) => x.client === v.client && x.id !== v.id), ...videos.filter((x) => x.client !== v.client)].filter((x) => x.height > x.width).slice(0, 4);
  const wa = whatsapp(site.whatsapp, `Hi Sardhar, I want a video like "${v.title}".`);
  const data = { "@context": "https://schema.org", "@type": "VideoObject", name: v.title, description: v.summary || v.title, thumbnailUrl: [absolute(v.poster)], contentUrl: absolute(v.src), duration: isoDuration(v.duration), creator: { "@type": "Person", name: "Sardhar Musthafa" }, keywords: v.tags.join(", ") };

  return (
    <>
      <script type="application/ld+json" dangerouslySetInnerHTML={jsonLd(data)} />
      <Header waLink={wa} />
      <main id="main" className="wrap piece">
        <div className={v.width > v.height ? "piece-in wide" : "piece-in"}>
          <video src={v.src} poster={v.poster} controls playsInline preload="metadata" style={{ aspectRatio: `${v.width} / ${v.height}` }} />
          <div>
            <h1>{v.title}</h1>
            <p className="soft">{client}, {v.kind.toLowerCase()}, {clock(v.duration)}</p>
            <p className="lead">{v.summary}</p>
            {v.tags.length > 0 && <ul className="tags">{v.tags.map((t) => <li key={t}>{t}</li>)}</ul>}
            <div className="actions">
              <a className="btn btn-ink" href={wa} target="_blank" rel="noopener"><WhatsAppIcon /> Ask for one like this</a>
              <Link className="btn btn-line" href="/#work">All videos</Link>
            </div>
          </div>
        </div>
        <h2>More videos</h2>
        <ul className="wall">
          {more.map((x) => (
            <li key={x.id} className="card">
              <Link className="slab" href={`/work/${x.id}`}>
                <span className="slab-face" style={{ aspectRatio: `${x.width} / ${x.height}` }}>
                  {/* eslint-disable-next-line @next/next/no-img-element */}
                  <img src={x.poster} alt="" loading="lazy" width={x.width} height={x.height} />
                </span>
                <span className="card-text"><strong>{x.title}</strong><span>{clients.find((c) => c.id === x.client)?.name}, {clock(x.duration)}</span></span>
              </Link>
            </li>
          ))}
        </ul>
      </main>
      <Footer site={site} waLink={wa} />
    </>
  );
}
