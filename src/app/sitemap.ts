import type { MetadataRoute } from "next";
import { absolute } from "@/lib/links";
import { getPublicContent } from "@/lib/store";

export default async function sitemap(): Promise<MetadataRoute.Sitemap> {
  const { videos } = await getPublicContent();
  return [
    { url: absolute("/"), priority: 1, changeFrequency: "weekly" },
    ...videos.map((v) => ({ url: absolute(`/work/${v.id}`), priority: 0.7, images: [absolute(v.poster)] })),
  ];
}
