import type { MetadataRoute } from "next";

const SITE_URL = process.env.NEXT_PUBLIC_SITE_URL || "http://localhost:3000";

const TOPIC_SLUGS = [
  "on-tap-va-bo-sung-phan-so",
  "so-thap-phan",
  "phep-tinh-so-thap-phan",
  "hinh-hoc-phang",
  "ti-so-phan-tram",
  "hinh-khoi-the-tich",
  "thoi-gian-chuyen-dong",
  "on-tap-tu-duy-lop-6",
];

export default function sitemap(): MetadataRoute.Sitemap {
  const staticPages = ["", "/toan-lop-5", "/kiem-tra", "/dang-nhap", "/dang-ky"].map((path) => ({
    url: `${SITE_URL}${path}`,
    lastModified: new Date(),
    changeFrequency: "weekly" as const,
    priority: path === "" ? 1.0 : 0.85,
  }));

  const topicPages = TOPIC_SLUGS.map((slug) => ({
    url: `${SITE_URL}/toan-lop-5/${slug}`,
    lastModified: new Date(),
    changeFrequency: "weekly" as const,
    priority: 0.8,
  }));

  return [...staticPages, ...topicPages];
}
