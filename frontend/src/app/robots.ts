import type { MetadataRoute } from "next";

const SITE_URL = process.env.NEXT_PUBLIC_SITE_URL || "http://localhost:3000";

export default function robots(): MetadataRoute.Robots {
  return {
    rules: [
      {
        userAgent: "*",
        allow: ["/", "/toan-lop-5", "/kiem-tra"],
        disallow: ["/admin", "/phu-huynh", "/hoc", "/luyen-tap"],
      },
    ],
    sitemap: `${SITE_URL}/sitemap.xml`,
  };
}
