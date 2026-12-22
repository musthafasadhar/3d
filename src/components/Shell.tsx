import Link from "next/link";
import { prettyPhone } from "@/lib/links";
import type { Site } from "@/lib/schema";
import { HalftoneEdge, WhatsAppIcon } from "./icons";

export function Header({ waLink }: { waLink: string }) {
  return (
    <header className="top">
      <a className="skip" href="#main">Skip to content</a>
      <Link className="brand" href="/">Sardhar Musthafa</Link>
      <nav aria-label="Main">
        <Link href="/#work">Work</Link>
        <Link href="/#order">Get an edit</Link>
        <Link href="/#course">Course</Link>
        <Link href="/#clients">Clients</Link>
      </nav>
      <a className="btn btn-ink small" href={waLink} target="_blank" rel="noopener"><WhatsAppIcon /> WhatsApp</a>
    </header>
  );
}

export function Footer({ site, waLink }: { site: Site; waLink: string }) {
  return (
    <footer className="foot">
      <HalftoneEdge id="foot" />
      <div className="foot-in">
        <div className="wrap">
          <h2>The footage is already on your phone. Send it.</h2>
          <a className="foot-phone" href={waLink} target="_blank" rel="noopener">{prettyPhone(site.whatsapp)}</a>
          <div className="foot-row">
            <a className="text-link" href={`mailto:${site.email}`}>{site.email}</a>
            <a className="text-link" href={`https://www.instagram.com/${site.instagram}`} target="_blank" rel="noopener">@{site.instagram}</a>
            <span>Vijayawada, Andhra Pradesh</span>
          </div>
          <p className="fine">Claude is made by Anthropic. This is an independent portfolio and isn't connected to Anthropic.</p>
        </div>
      </div>
    </footer>
  );
}
