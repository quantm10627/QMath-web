"use client";

import React, { useState } from "react";
import Link from "next/link";
import { motion } from "framer-motion";
import { ArrowRight, BookOpen, CheckCircle2, ClipboardCheck, Gift, Sparkles } from "lucide-react";
import { PublicHeader } from "@/components/layout/PublicHeader";
import { MascotPanda } from "@/components/ui/MascotPanda";
import { MathText } from "@/components/ui/MathText";
import { QButton } from "@/components/ui/QButton";

const SAMPLE_OPTIONS = [
  { id: "A", label: "$3{,}46$" },
  { id: "B", label: "$33{,}6$" },
  { id: "C", label: "$3{,}36$" },
  { id: "D", label: "$0{,}336$" },
];

export default function LandingPage() {
  const [picked, setPicked] = useState<string | null>(null);
  const isCorrect = picked === "C";

  return (
    <div className="min-h-screen flex flex-col bg-[#F7FAF7] text-[#18221D]">
      <PublicHeader />

      {/* Calm, Spacious Editorial Hero with Live Interactive Grade 5 Math Moment */}
      <section className="max-w-6xl w-full mx-auto px-4 sm:px-6 pt-12 pb-16 lg:pt-20 lg:pb-24">
        <motion.div
          initial={{ opacity: 0, y: 12 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.45, ease: [0.22, 1, 0.36, 1] }}
          className="grid grid-cols-1 lg:grid-cols-[1.08fr_0.92fr] gap-12 lg:gap-16 items-center"
        >
          {/* Left: Clean Unified Typography — zero decorative eyebrow pills or multi-color headline clutter */}
          <div className="space-y-6">
            <h1 className="text-4xl sm:text-[46px] font-bold tracking-tight text-[#18221D] leading-[1.18]">
              Học Toán Lớp 5 nhẹ nhàng, hiểu bản chất từng bài toán.
            </h1>

            <p className="text-lg text-[#45564D] leading-relaxed max-w-xl">
              Lộ trình 8 chương bám sát cả 3 bộ sách giáo khoa, bài tập trực quan rõ số, Gia sư Gấu Trúc Pipo gợi mở từng bước và đề kiểm tra 15, 30, 60 phút giúp con vững tâm trước kỳ thi.
            </p>

            <div className="flex flex-wrap items-center gap-3.5 pt-2">
              <Link href="/dang-nhap">
                <QButton size="lg" variant="emerald">
                  Bắt đầu học ngay <ArrowRight className="w-4 h-4" />
                </QButton>
              </Link>
              <Link href="/toan-lop-5">
                <QButton size="lg" variant="ghost">
                  Xem chương trình Lớp 5
                </QButton>
              </Link>
            </div>

            <p className="text-sm text-[#52635A] pt-1">
              Hỗ trợ đồng bộ 3 bộ sách: Kết nối tri thức, Chân trời sáng tạo và Cánh Diều.
            </p>
          </div>

          {/* Right: Interactive Live Math Card + Panda Pipo */}
          <div className="bg-white rounded-[28px] border border-[#DCE7DE] shadow-card p-6 sm:p-7 space-y-5">
            <div className="flex items-center gap-4 pb-4 border-b border-[#EDF3EE]">
              <MascotPanda
                size={74}
                mood={picked === null ? "happy" : isCorrect ? "celebrate" : "encourage"}
                hatKey="hat_explorer"
                animate
              />
              <div className="space-y-0.5">
                <div className="font-bold text-base text-[#18221D]">Thử nhanh một câu cùng Pipo</div>
                <p className="text-sm text-[#52635A]">
                  {picked === null
                    ? "Chọn đáp án đúng bên dưới nhé!"
                    : isCorrect
                    ? "Chính xác! Cả hai thừa số có tổng cộng 2 chữ số thập phân."
                    : "Thử đếm lại tổng số chữ số sau dấu phẩy của cả hai số nhé!"}
                </p>
              </div>
            </div>

            <div className="qmath-prompt-math text-[20px] sm:text-[22px] font-semibold text-[#18221D]">
              Tính kết quả phép nhân: <MathText text="$1{,}2 \times 2{,}8$" />
            </div>

            <div className="grid grid-cols-2 gap-3">
              {SAMPLE_OPTIONS.map((opt) => {
                const selected = picked === opt.id;
                const stateCls = selected
                  ? opt.id === "C"
                    ? "bg-emerald-50 border-emerald-500 text-emerald-900"
                    : "bg-[#EBF9EF] border-[#16A34A] text-[#14532D]"
                  : "bg-white border-[#DCE7DE] border-b-[3px] hover:bg-[#F7FAF7] text-[#18221D]";
                return (
                  <motion.button
                    key={opt.id}
                    type="button"
                    whileTap={{ scale: 0.97 }}
                    onClick={() => setPicked(opt.id)}
                    className={`qmath-option-math flex items-center gap-3 px-4 py-3.5 rounded-2xl border transition-colors ${stateCls}`}
                  >
                    <span className="w-8 h-8 rounded-xl bg-[#EFF5F0] text-[#45564D] font-bold text-sm flex items-center justify-center shrink-0">
                      {opt.id}
                    </span>
                    <span className="text-xl font-semibold">
                      <MathText text={opt.label} />
                    </span>
                  </motion.button>
                );
              })}
            </div>
          </div>
        </motion.div>
      </section>

      {/* Clean 3-Column Learning Value Strip (No boxed SaaS clutter, generous breathing room) */}
      <section className="border-t border-[#E2ECE4] bg-white">
        <div className="max-w-6xl mx-auto px-4 sm:px-6 py-16 lg:py-20">
          <div className="max-w-xl mb-12 space-y-2">
            <h2 className="text-2xl sm:text-3xl font-bold text-[#18221D] tracking-tight">
              Tập trung trọn vẹn vào sự tiến bộ của con
            </h2>
            <p className="text-[#52635A]">
              Mọi bài học, gợi ý và phần thưởng đều được thiết kế để trẻ tự tin suy nghĩ và yêu thích môn Toán mỗi ngày.
            </p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-10">
            <div className="space-y-3">
              <div className="w-11 h-11 rounded-2xl bg-[#EBF7EE] text-[#16A34A] flex items-center justify-center">
                <BookOpen className="w-5 h-5" />
              </div>
              <h3 className="text-lg font-bold text-[#18221D]">Lộ trình 3 chặng dễ theo dõi</h3>
              <p className="text-[15px] text-[#52635A] leading-relaxed">
                Mỗi bài học chia rõ Cơ bản, Thực hành và Nâng cao kèm hình vẽ trực quan. Câu làm sai được ôn lại nhẹ nhàng đến khi con thực sự hiểu.
              </p>
            </div>

            <div className="space-y-3">
              <div className="w-11 h-11 rounded-2xl bg-[#EBF9EF] text-[#16A34A] flex items-center justify-center">
                <Sparkles className="w-5 h-5" />
              </div>
              <h3 className="text-lg font-bold text-[#18221D]">Gia sư Gấu Trúc Pipo gợi mở</h3>
              <p className="text-[15px] text-[#52635A] leading-relaxed">
                Khi gặp bài khó, Pipo không đưa đáp án sẵn mà chia nhỏ từng bước tính để con tự suy luận và ghi nhớ lâu hơn.
              </p>
            </div>

            <div className="space-y-3">
              <div className="w-11 h-11 rounded-2xl bg-[#EBF9EF] text-[#15803D] flex items-center justify-center">
                <Gift className="w-5 h-5" />
              </div>
              <h3 className="text-lg font-bold text-[#18221D]">Luyện đề thi & đổi quà cùng Ba/Mẹ</h3>
              <p className="text-[15px] text-[#52635A] leading-relaxed">
                Đề kiểm tra 15, 30, 60 phút có phân tích điểm mạnh yếu và hệ thống Sao Vàng đổi quà thực tế do chính phụ huynh tạo và trao thưởng.
              </p>
            </div>
          </div>

          <div className="mt-14 pt-8 border-t border-[#EDF3EE] flex flex-wrap items-center justify-between gap-4">
            <div className="flex flex-wrap items-center gap-6 text-sm font-medium text-[#45564D]">
              <span className="flex items-center gap-2">
                <CheckCircle2 className="w-4 h-4 text-[#16A34A]" /> Học sinh đăng nhập bằng tên dễ nhớ
              </span>
              <span className="flex items-center gap-2">
                <ClipboardCheck className="w-4 h-4 text-[#16A34A]" /> Phụ huynh theo dõi báo cáo & giao bài
              </span>
            </div>
            <Link href="/dang-nhap">
              <QButton variant="emerald">Mở góc học tập</QButton>
            </Link>
          </div>
        </div>
      </section>

      <footer className="mt-auto border-t border-[#E2ECE4] bg-[#F7FAF7] py-6 px-4 text-center text-sm text-[#52635A]">
        © 2026 QMath — Học Toán Lớp 5 cùng Gấu Trúc Pipo.
      </footer>
    </div>
  );
}
