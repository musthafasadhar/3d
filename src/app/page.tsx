import { Clients } from "@/components/Clients";
import { Course } from "@/components/Course";
import { Hero } from "@/components/Hero";
import { Order } from "@/components/Order";
import { Race } from "@/components/Race";
import { Footer, Header } from "@/components/Shell";
import { Work } from "@/components/Work";
import { absolute, jsonLd, siteUrl, whatsapp } from "@/lib/links";
import { getPublicContent } from "@/lib/store";

export default async function Home() {
  const { site, clients, videos, sections } = await getPublicContent();
  const tall = videos.filter((v) => v.height > v.width);
  const picked = tall.filter((v) => v.featured);
  const hero = (picked.length >= 5 ? picked : [...picked, ...tall.filter((v) => !v.featured)].slice(0, 6)).slice(0, 9);
  const wa = whatsapp(site.whatsapp, "Hi Sardhar, I saw your website. I want a video edited.");

  const me = { "@type": "Person", "@id": `${siteUrl()}/#sardhar`, name: "Sardhar Musthafa", jobTitle: "Claude video editor, content creator and startup founder", email: `mailto:${site.email}`, telephone: `+${site.whatsapp}`, url: siteUrl(), address: { "@type": "PostalAddress", addressLocality: "Vijayawada", addressRegion: "Andhra Pradesh", addressCountry: "IN" }, sameAs: [`https://www.instagram.com/${site.instagram}`] };
  const data = {
    "@context": "https://schema.org",
    "@graph": [
      me,
      { "@type": "WebSite", "@id": `${siteUrl()}/#site`, url: siteUrl(), name: "Sardhar Musthafa", inLanguage: "en-IN" },
      { "@type": "Service", name: "Video editing with Claude", serviceType: "Video editing", provider: { "@id": me["@id"] }, areaServed: "IN", description: site.intro },
      { "@type": "Course", name: site.courseTitle, description: site.courseIntro, provider: { "@id": me["@id"] }, offers: { "@type": "Offer", price: site.coursePrice, priceCurrency: "INR", category: "Paid" } },
      { "@type": "FAQPage", mainEntity: site.faqs.map((f) => ({ "@type": "Question", name: f.q, acceptedAnswer: { "@type": "Answer", text: f.a } })) },
      { "@type": "ItemList", itemListElement: videos.map((v, i) => ({ "@type": "ListItem", position: i + 1, url: absolute(`/work/${v.id}`), name: v.title })) },
    ],
  };

  return (
    <>
      <script type="application/ld+json" dangerouslySetInnerHTML={jsonLd(data)} />
      <Header waLink={wa} />
      <main id="main">
        <Hero site={site} videos={hero} waLink={wa} />
        <Work videos={videos} clients={clients} phone={site.whatsapp} />
        <Race />
        <Order phone={site.whatsapp} price={site.editPrice} />
        <Course site={site} />
        <Clients clients={clients} videos={videos} />
        {sections.map((s) => (
          <section key={s.id} id={s.id} className="extra wrap" aria-labelledby={`${s.id}-h`}>
            <div>
              <h2 id={`${s.id}-h`}>{s.title}</h2>
              {s.body.split(/\n{2,}/).filter(Boolean).map((p, i) => <p key={i} className="lead">{p}</p>)}
              {s.buttonUrl && s.buttonLabel && <a className="btn btn-ink" href={s.buttonUrl} target="_blank" rel="noopener">{s.buttonLabel}</a>}
            </div>
            {/* eslint-disable-next-line @next/next/no-img-element */}
            {s.media && s.mediaType === "image" && <img src={s.media} alt="" loading="lazy" />}
            {s.media && s.mediaType === "video" && <video src={s.media} controls playsInline preload="metadata" />}
          </section>
        ))}
        <section className="about wrap" id="about" aria-labelledby="about-h">
          <h2 id="about-h">Sardhar Musthafa</h2>
          <div>
            {site.about.split(/\n{2,}/).filter(Boolean).map((p, i) => <p key={i} className="lead">{p}</p>)}
            <a className="text-link" href={`https://www.instagram.com/${site.instagram}`} target="_blank" rel="noopener">@{site.instagram} on Instagram</a>
          </div>
        </section>
        {site.faqs.length > 0 && (
          <section className="faq wrap" id="questions" aria-labelledby="faq-h">
            <h2 id="faq-h">Before you message me</h2>
            <div>{site.faqs.map((f) => <details key={f.q}><summary>{f.q}</summary><p>{f.a}</p></details>)}</div>
          </section>
        )}
      </main>
      <Footer site={site} waLink={wa} />
    </>
  );
}
