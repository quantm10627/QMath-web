import type { Metadata } from "next";
import { Be_Vietnam_Pro } from "next/font/google";
import "katex/dist/katex.min.css";
import "./globals.css";
import { AuthProvider } from "@/lib/auth-context";
import { MotionProvider } from "@/lib/font-context";

const beVietnam = Be_Vietnam_Pro({
  subsets: ["latin", "vietnamese"],
  weight: ["400", "500", "600", "700"],
  variable: "--font-be-vietnam",
  display: "swap",
});

export const metadata: Metadata = {
  title: {
    default: "QMath — Học Toán Lớp 5 Cùng Gấu Trúc Pipo",
    template: "%s | QMath Toán Lớp 5",
  },
  description:
    "Nền tảng học Toán Lớp 5 theo chương trình mới (Kết nối tri thức, Chân trời sáng tạo, Cánh Diều) với bài tập tương tác, Gia sư AI Gấu Trúc Pipo, đề kiểm tra 15/30/60 phút và góc đồng hành Phụ huynh.",
  keywords: ["Toán lớp 5", "học toán tiểu học", "ôn thi vào lớp 6", "gia sư toán AI", "QMath"],
  openGraph: {
    title: "QMath — Học Toán Lớp 5 Nhẹ Nhàng, Hiểu Bản Chất Từng Bài Toán",
    description:
      "Lộ trình Toán Lớp 5 trực quan, Gia sư AI Gấu Trúc Pipo gợi mở từng bước, luyện đề kiểm tra 15/30/60 phút và đồng hành Phụ huynh.",
    type: "website",
    locale: "vi_VN",
  },
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="vi" className={beVietnam.variable}>
      <body className="font-sans bg-[#F7FBF8] text-[#14261C] min-h-screen selection:bg-emerald-200 selection:text-emerald-950">
        <MotionProvider>
          <AuthProvider>{children}</AuthProvider>
        </MotionProvider>
      </body>
    </html>
  );
}
