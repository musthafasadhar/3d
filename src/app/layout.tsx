import type { Metadata, Viewport } from "next";
import { Anek_Telugu } from "next/font/google";
import type { ReactNode } from "react";
import { siteUrl } from "@/lib/links";
import "./globals.css";

// One family by an Indian type foundry. It has a width axis, and covers both Latin and Telugu.
const anek = Anek_Telugu({ subsets: ["latin"], axes: ["wdth"], variable: "--font-anek", display: "swap" });

const title = "Sardhar Musthafa | Claude video editor in Vijayawada";
const description = "Get your video in 30 minutes. Reels, launch films and motion graphics edited with Claude for businesses and creators, plus a ₹50 course to learn it yourself.";

export const metadata: Metadata = {
  metadataBase: new URL(siteUrl()),
  title: { default: title, template: "%s | Sardhar Musthafa" },
  description,
  keywords: ["Claude video editor", "AI video editor", "video editor Vijayawada", "video editor Hyderabad", "Instagram reel editing", "Telugu reels editor", "motion graphics", "video editing in 30 minutes", "Claude video editing course", "learn Claude", "Sardhar Musthafa", "ig_cyberwar"],
  authors: [{ name: "Sardhar Musthafa", url: siteUrl() }],
  creator: "Sardhar Musthafa",
  alternates: { canonical: "/" },
  openGraph: { type: "website", locale: "en_IN", siteName: "Sardhar Musthafa", title, description, url: "/", images: [{ url: "/og.jpg", width: 1200, height: 630, alt: "Get your video in 30 minutes. Sardhar Musthafa, Claude video editor." }] },
  twitter: { card: "summary_large_image", title, description, images: ["/og.jpg"] },
  robots: { index: true, follow: true, googleBot: { "max-image-preview": "large", "max-video-preview": -1 } },
};

export const viewport: Viewport = { themeColor: "#ffffff", colorScheme: "light" };

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="en-IN" className={anek.variable}>
      <body>{children}</body>
    </html>
  );
}
