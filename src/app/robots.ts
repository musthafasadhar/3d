import type { MetadataRoute } from "next";
import { absolute } from "@/lib/links";

export default function robots(): MetadataRoute.Robots {
  return { rules: { userAgent: "*", allow: "/", disallow: ["/admin", "/api/"] }, sitemap: absolute("/sitemap.xml") };
}
