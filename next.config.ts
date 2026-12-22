import type { NextConfig } from "next";

const longCache = [{ key: "Cache-Control", value: "public, max-age=2592000, stale-while-revalidate=86400" }];

const config: NextConfig = {
  poweredByHeader: false,
  async headers() {
    return [
      {
        source: "/:path*",
        headers: [
          { key: "X-Content-Type-Options", value: "nosniff" },
          { key: "X-Frame-Options", value: "DENY" },
          { key: "Referrer-Policy", value: "strict-origin-when-cross-origin" },
        ],
      },
      { source: "/videos/:path*", headers: longCache },
      { source: "/previews/:path*", headers: longCache },
      { source: "/posters/:path*", headers: longCache },
    ];
  },
};

export default config;
