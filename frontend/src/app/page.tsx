"use client";

import React, { useState } from "react";
import Link from "next/link";
import { AnimatePresence, motion } from "framer-motion";
import {
  ArrowDown,
  ArrowRight,
  BookOpen,
  CheckCircle2,
  ClipboardCheck,
  Gift,
  Minus,
  Plus,
  Sparkles,
  Star,
  Volume2,
  VolumeX,
} from "lucide-react";
import { PublicHeader } from "@/components/layout/PublicHeader";
import { LoginPanel } from "@/components/auth/LoginPanel";
import { MascotPanda } from "@/components/ui/MascotPanda";
import { PandaClassroomBackdrop } from "@/components/ui/PandaClassroomBackdrop";
import { MathText } from "@/components/ui/MathText";
import {
  isSoundEnabled,
  playCorrectSound,
  playWrongSound,
  setSoundEnabled,
} from "@/lib/sound";
import { formatVnText } from "@/lib/vn-text";

const SAMPLE_OPTIONS = [
  { id: "A", label: "$3{,}46$" },
  { id: "B", label: "$33{,}6$" },
  { id: "C", label: "$3{,}36$" },
  { id: "D", label: "$0{,}336$" },
];

const DEMO_MODES = [
  { id: "inline", label: "Điền ô trống" },
  { id: "reverse", label: "Lắp phép tính ngược" },
  { id: "compare", label: "Điền dấu > < =" },
  { id: "mcq", label: "Trắc nghiệm" },
] as const;

const REVERSE_BANK = [
  { id: "1,2", label: "$1{,}2$" },
  { id: "×", label: "$\\times$" },
  { id: "2,8", label: "$2{,}8$" },
  { id: "+", label: "$+$" },
  { id: "0,28", label: "$0{,}28$" },
];

const FAQS = [
  {
    q: "QMath có bám sát sách giáo khoa Toán Lớp 5 của Bộ GD&ĐT không?",
    a: "Có. Toàn bộ 8 chương và 32 bài học bám chuẩn bộ Sách giáo khoa Toán Lớp 5 thống nhất (Tập 1 & Tập 2) của Bộ Giáo dục và Đào tạo, với nhiều dạng bài tập tương tác sinh động thay vì chỉ trắc nghiệm đơn thuần.",
  },
  {
    q: "Học sinh lớp 5 chưa có email riêng thì đăng nhập bằng cách nào?",
    a: "Học sinh chỉ cần tên đăng nhập ngắn gọn (ví dụ: be_minh) và mật khẩu dễ nhớ. Phụ huynh có thể tạo tài khoản cho con hoặc liên kết bằng mã mời 6 ký tự ngay trong trang Phụ huynh.",
  },
  {
    q: "Khi con làm sai bài tập, QMath hỗ trợ như thế nào?",
    a: "Con luôn được thử lại thoải mái mà không bị gián đoạn. Nếu gặp câu khó, Gia sư Gấu Trúc Pipo sẽ gợi mở từng bước nhỏ để con tự tính ra đáp án và hiểu bản chất bài toán.",
  },
  {
    q: "Phụ huynh theo dõi tiến độ và thưởng quà thực tế cho con ra sao?",
    a: "Trên bảng điều khiển Phụ huynh, Ba/Mẹ xem được điểm mạnh yếu từng chương, kết quả đề kiểm tra 15/30/60 phút, giao mục tiêu học và tự tạo danh sách quà thật để con dùng Sao Vàng tích lũy đổi thưởng.",
  },
];

const EASE_SUPERHI = [0.22, 1, 0.36, 1] as const;

export default function LandingPage() {
  const [demoMode, setDemoMode] = useState<(typeof DEMO_MODES)[number]["id"]>("inline");
  const [picked, setPicked] = useState<string | null>(null);
  const [inlineVal, setInlineVal] = useState<string>("");
  const [inlineChecked, setInlineChecked] = useState<boolean>(false);
  const [compareSign, setCompareSign] = useState<string | null>(null);
  const [reverseSlots, setReverseSlots] = useState<Array<string | null>>([null, null, null]);
  const [soundOn, setSoundOn] = useState<boolean>(true);
  const [openFaq, setOpenFaq] = useState<number>(0);

  React.useEffect(() => {
    setSoundOn(isSoundEnabled());
  }, []);

  const toggleSound = () => {
    const next = !soundOn;
    setSoundOn(next);
    setSoundEnabled(next);
  };

  const inlineNorm = inlineVal.trim().replace(".", ",");
  const inlineAnswered = inlineChecked && inlineNorm.length > 0;
  const inlineCorrect = inlineNorm === "2,8" || inlineNorm === "2,80";

  const checkInlineDemo = () => {
    if (!inlineNorm) return;
    setInlineChecked(true);
    if (inlineCorrect) playCorrectSound();
    else playWrongSound();
  };

  const compareCorrect = compareSign === "<";

  const reverseFull = reverseSlots.every(Boolean);
  const reverseCorrect =
    (reverseSlots[0] === "1,2" && reverseSlots[1] === "×" && reverseSlots[2] === "2,8") ||
    (reverseSlots[0] === "2,8" && reverseSlots[1] === "×" && reverseSlots[2] === "1,2");

  const isCorrect =
    demoMode === "mcq"
      ? picked === "C"
      : demoMode === "inline"
      ? inlineCorrect
      : demoMode === "compare"
      ? compareCorrect
      : reverseCorrect;

  const hasAnswered =
    demoMode === "mcq"
      ? picked !== null
      : demoMode === "inline"
      ? inlineAnswered
      : demoMode === "compare"
      ? compareSign !== null
      : reverseFull;

  const pipoHint = (() => {
    if (!hasAnswered) {
      if (demoMode === "inline") return "Thử điền thừa số còn thiếu vào ô trống nhé! (Gợi ý: 3,36 : 1,2)";
      if (demoMode === "reverse") return "Chạm các thẻ số và dấu để lắp phép tính có kết quả bằng 3,36!";
      if (demoMode === "compare") return "So sánh tích 1,2 × 2,8 với 3,5 rồi chọn dấu >, =, < nhé!";
      return "Chọn đáp án đúng bên dưới để xem phản hồi ngay nhé!";
    }
    if (isCorrect) {
      return "Chính xác! Con vừa chinh phục bài toán nhân số thập phân rất xuất sắc!";
    }
    if (demoMode === "inline") return "Gợi ý: lấy 3,36 chia cho 1,2 — kết quả là một số thập phân gần 3 nhé!";
    if (demoMode === "reverse") return "Thử nhẩm 1 × 3 ≈ 3 — con chọn phép nhân giữa 1,2 và 2,8 xem sao!";
    if (demoMode === "compare") return "Nhẩm nhanh: 1,2 × 2,8 = 3,36, bé hơn hay lớn hơn 3,5 nhỉ?";
    return "Gợi ý từ Pipo: thử đếm lại tổng số chữ số sau dấu phẩy của cả hai số nhé!";
  })();

  return (
    <div className="min-h-screen flex flex-col bg-[#F7FBF8] text-[#14261C] overflow-x-clip">
      <PublicHeader floating />

      {/* =====================================================================
          1. FULL-SCREEN 100VH HERO (Imogen-style Full-Bleed Forest Classroom)
             Sunlit Bamboo Forest + Elder Teacher Panda (animated pointer stick)
             + Young Student Pandas at Wooden Desks
         ===================================================================== */}
      <section className="relative h-[100svh] min-h-[660px] w-full flex flex-col justify-between items-center px-4 sm:px-6 pt-24 sm:pt-28 pb-7 overflow-hidden">
        <PandaClassroomBackdrop variant="hero" />

        {/* Upper-Center Editorial Headline floating calmly in the sunlit bamboo clearing */}
        <motion.div
          initial={{ opacity: 0, y: 14 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.55, ease: EASE_SUPERHI }}
          className="relative z-10 max-w-4xl mx-auto text-center space-y-4"
        >
          <h1 className="text-3xl sm:text-4xl lg:text-[48px] font-bold tracking-tight text-[#14261C] leading-[1.16] drop-shadow-[0_2px_16px_rgba(255,255,255,0.92)]">
            <span className="block">{formatVnText("Học Toán Lớp 5 nhẹ nhàng,")}</span>
            <span className="block">{formatVnText("hiểu bản chất từng bài toán.")}</span>
          </h1>

          <p className="text-sm sm:text-base lg:text-[17px] font-medium text-[#2A4235] leading-relaxed max-w-2xl mx-auto drop-shadow-[0_1px_10px_rgba(255,255,255,0.95)]">
            <span className="sm:block">
              {formatVnText("Bám sát SGK Toán Lớp 5 thống nhất (Tập 1 & Tập 2) với đa dạng bài tập tương tác,")}
            </span>{" "}
            <span className="sm:block">
              {formatVnText("Gia sư Gấu Trúc Pipo gợi mở từng bước và đề kiểm tra 15, 30, 60 phút.")}
            </span>
          </p>

          {/* Compact Pill CTAs (Imogen + SuperHi restraint) */}
          <div className="flex flex-wrap items-center justify-center gap-3 pt-1">
            <a
              href="#dang-nhap-nhanh"
              className="inline-flex items-center gap-2 px-7 py-3.5 rounded-full bg-[#16A34A] hover:bg-[#15803D] text-white font-semibold text-[15px] shadow-[0_10px_28px_rgba(22,163,74,0.28)] transition-all duration-300"
            >
              Bắt đầu học ngay <ArrowRight className="w-4 h-4" />
            </a>
            <Link
              href="/toan-lop-5"
              className="inline-flex items-center gap-2 px-7 py-3.5 rounded-full bg-white/88 hover:bg-white backdrop-blur-md border border-[#DCECE1] text-[#14261C] font-semibold text-[15px] shadow-[0_8px_24px_rgba(20,38,28,0.08)] transition-all duration-300"
            >
              Xem chương trình Lớp 5
            </Link>
          </div>
        </motion.div>

        {/* Bottom Imogen-style Minimal Scroll Cue (leaves the entire classroom scene completely clear!) */}
        <motion.a
          href="#thu-nhanh"
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ duration: 0.6, delay: 0.35 }}
          className="relative z-10 inline-flex items-center gap-2 px-4 py-2 rounded-full bg-white/82 hover:bg-white backdrop-blur-md border border-white/90 text-xs sm:text-sm font-semibold text-[#14261C] shadow-[0_6px_20px_rgba(20,38,28,0.12)] transition-colors"
        >
          <span>Thử nhanh 1 câu toán cùng Pipo</span>
          <motion.span
            animate={{ y: [0, 3, 0] }}
            transition={{ duration: 1.8, repeat: Infinity, ease: "easeInOut" }}
          >
            <ArrowDown className="w-3.5 h-3.5 text-[#16A34A]" />
          </motion.span>
        </motion.a>
      </section>

      {/* =====================================================================
          1B. INTERACTIVE GRADE 5 MATH PREVIEW CARD (Cleanly below the full-screen Hero)
         ===================================================================== */}
      <section id="thu-nhanh" className="max-w-5xl w-full mx-auto px-4 sm:px-6 pt-12 pb-6 sm:pt-16 scroll-mt-20">
        <motion.div
          initial={{ opacity: 0, y: 18 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true, amount: 0.25 }}
          transition={{ duration: 0.45, ease: EASE_SUPERHI }}
          className="max-w-3xl mx-auto bg-white rounded-[32px] border border-[#DCECE1] shadow-[0_14px_40px_rgba(20,38,28,0.06)] p-6 sm:p-8 space-y-6"
        >
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-5 border-b border-[#EBF3ED]">
            <div className="flex items-center gap-3.5">
              <MascotPanda
                size={60}
                mood={!hasAnswered ? "happy" : isCorrect ? "celebrate" : "encourage"}
                hatKey="hat_explorer"
                animate
              />
              <div>
                <div className="font-bold text-base text-[#14261C]">
                  {formatVnText("Cùng 1 bài toán, 4 cách hỏi sinh động chuẩn SGK Toán 5")}
                </div>
                <p className="text-sm text-[#4B6356] mt-0.5">{formatVnText(pipoHint)}</p>
              </div>
            </div>
            <div className="self-start sm:self-center flex items-center gap-2 shrink-0">
              <span className="px-3.5 py-1 rounded-full text-xs font-semibold bg-[#EBF9EF] text-[#15803D] border border-[#BBF7D0]">
                Học kỳ 1 · SGK Tập 1
              </span>
              <button
                type="button"
                onClick={toggleSound}
                aria-label={soundOn ? "Tắt âm thanh" : "Bật âm thanh"}
                title={soundOn ? "Đang bật âm thanh phản hồi" : "Đang tắt âm thanh"}
                className={`p-1.5 rounded-full border transition-colors ${
                  soundOn
                    ? "bg-[#EBF9EF] border-[#BBF7D0] text-[#15803D]"
                    : "bg-white border-[#DCECE1] text-[#8AA394]"
                }`}
              >
                {soundOn ? <Volume2 className="w-4 h-4" /> : <VolumeX className="w-4 h-4" />}
              </button>
            </div>
          </div>

          {/* 4-Format Switcher Pills */}
          <div className="flex flex-wrap gap-2">
            {DEMO_MODES.map((m) => (
              <button
                key={m.id}
                type="button"
                onClick={() => setDemoMode(m.id)}
                className={`px-3.5 py-1.5 rounded-full text-xs sm:text-sm font-semibold border transition-colors ${
                  demoMode === m.id
                    ? "bg-[#16A34A] text-white border-[#15803D]"
                    : "bg-[#F7FBF8] text-[#4B6356] border-[#DCECE1] hover:bg-[#EBF9EF]"
                }`}
              >
                {m.label}
              </button>
            ))}
          </div>

          {/* Mode 1: Inline Blank (Điền trực tiếp vào ô trống trong phép tính) */}
          {demoMode === "inline" && (
            <div className="p-5 sm:p-6 rounded-2xl bg-[#F7FBF8] border border-[#DCECE1] flex flex-wrap items-center justify-center gap-3 text-2xl sm:text-3xl font-bold text-[#14261C]">
              <span className="qmath-prompt-math"><MathText text="$1{,}2 \times$" /></span>
              <input
                type="text"
                value={inlineVal}
                onChange={(e) => {
                  setInlineVal(e.target.value);
                  setInlineChecked(false);
                }}
                onKeyDown={(e) => {
                  if (e.key === "Enter") checkInlineDemo();
                }}
                placeholder="?"
                className={`w-24 text-center py-2 px-3 rounded-2xl border-2 text-2xl font-bold focus:outline-none transition-all ${
                  !inlineAnswered
                    ? "bg-white border-dashed border-[#16A34A]"
                    : inlineCorrect
                    ? "bg-[#EBF9EF] border-[#16A34A] text-[#14532D]"
                    : "bg-[#FEF9C3] border-[#FACC15] text-[#854D0E]"
                }`}
              />
              <span className="qmath-prompt-math"><MathText text="$= 3{,}36$" /></span>
              <button
                type="button"
                disabled={!inlineNorm}
                onClick={checkInlineDemo}
                className="ml-2 px-5 py-2.5 rounded-full bg-[#16A34A] hover:bg-[#15803D] disabled:opacity-40 text-white text-sm font-semibold transition-colors"
              >
                Kiểm tra
              </button>
            </div>
          )}

          {/* Mode 2: Reverse Equation Word Bank (Lắp phép tính từ đáp án cho sẵn) */}
          {demoMode === "reverse" && (
            <div className="space-y-4">
              <div className="p-5 rounded-2xl bg-[#F7FBF8] border border-[#DCECE1] flex flex-wrap items-center justify-center gap-2.5 text-2xl font-bold">
                {reverseSlots.map((slotVal, idx) => (
                  <button
                    key={idx}
                    type="button"
                    onClick={() => {
                      if (!slotVal) return;
                      const next = [...reverseSlots];
                      next[idx] = null;
                      setReverseSlots(next);
                    }}
                    className={`min-w-[74px] h-12 px-4 rounded-2xl border-2 font-bold text-xl transition-all ${
                      slotVal
                        ? reverseFull && !reverseCorrect
                          ? "bg-[#FEF9C3] border-[#FACC15] text-[#854D0E]"
                          : "bg-[#16A34A] border-[#15803D] text-white"
                        : "bg-white border-dashed border-[#16A34A] text-[#8AA394]"
                    }`}
                  >
                    {slotVal ? <MathText text={REVERSE_BANK.find((b) => b.id === slotVal)?.label || slotVal} /> : "?"}
                  </button>
                ))}
                <span className="qmath-prompt-math ml-1"><MathText text="$= 3{,}36$" /></span>
              </div>
              <div className="flex flex-wrap justify-center gap-2.5">
                {REVERSE_BANK.map((tok) => {
                  const used = reverseSlots.includes(tok.id);
                  return (
                    <button
                      key={tok.id}
                      type="button"
                      disabled={used}
                      onClick={() => {
                        const emptyIdx = reverseSlots.findIndex((s) => !s);
                        if (emptyIdx < 0) return;
                        const next = [...reverseSlots];
                        next[emptyIdx] = tok.id;
                        setReverseSlots(next);
                        if (next.every(Boolean)) {
                          const ok =
                            (next[0] === "1,2" && next[1] === "×" && next[2] === "2,8") ||
                            (next[0] === "2,8" && next[1] === "×" && next[2] === "1,2");
                          if (ok) playCorrectSound();
                          else playWrongSound();
                        }
                      }}
                      className={`qmath-option-math px-4 py-2.5 rounded-2xl border border-b-[3px] font-bold text-lg transition-all ${
                        used
                          ? "bg-[#F1F8F3] border-[#DCECE1] opacity-40 cursor-not-allowed"
                          : "bg-white border-[#DCECE1] hover:border-[#16A34A] hover:bg-[#EBF9EF]"
                      }`}
                    >
                      <MathText text={tok.label} />
                    </button>
                  );
                })}
              </div>
            </div>
          )}

          {/* Mode 3: Compare Sign (> < =) with Live Tilting Balance Scale */}
          {demoMode === "compare" && (
            <div className="space-y-4">
              <div className="p-5 rounded-2xl bg-[#F7FBF8] border border-[#DCECE1] flex flex-col items-center gap-3">
                <div className="flex items-center justify-center gap-4 text-xl sm:text-2xl font-bold">
                  <motion.div
                    animate={{ y: compareSign === ">" ? 6 : compareSign === "<" ? -6 : 0 }}
                    className="qmath-option-math px-4 py-2.5 rounded-2xl bg-white border border-[#DCECE1]"
                  >
                    <MathText text="$1{,}2 \times 2{,}8$" />
                  </motion.div>
                  <span
                    className={`w-12 h-12 rounded-2xl border-2 flex items-center justify-center text-2xl font-black ${
                      compareSign
                        ? compareCorrect
                          ? "bg-[#16A34A] border-[#15803D] text-white"
                          : "bg-[#FEF9C3] border-[#FACC15] text-[#854D0E]"
                        : "bg-white border-dashed border-[#16A34A] text-[#16A34A]"
                    }`}
                  >
                    {compareSign || "?"}
                  </span>
                  <motion.div
                    animate={{ y: compareSign === "<" ? 6 : compareSign === ">" ? -6 : 0 }}
                    className="qmath-option-math px-4 py-2.5 rounded-2xl bg-white border border-[#DCECE1]"
                  >
                    <MathText text="$3{,}5$" />
                  </motion.div>
                </div>
                <svg viewBox="0 0 240 44" className="w-44 h-9 overflow-visible">
                  <motion.g
                    animate={{ rotate: compareSign === ">" ? -9 : compareSign === "<" ? 9 : 0 }}
                    style={{ transformOrigin: "120px 18px" }}
                  >
                    <line x1="28" y1="18" x2="212" y2="18" stroke="#15803D" strokeWidth="4.5" strokeLinecap="round" />
                    <circle cx="34" cy="18" r="5" fill="#22C55E" />
                    <circle cx="206" cy="18" r="5" fill="#22C55E" />
                  </motion.g>
                  <polygon points="120,16 105,40 135,40" fill="#166534" />
                  <circle cx="120" cy="18" r="4" fill="#FACC15" />
                </svg>
              </div>
              <div className="grid grid-cols-3 gap-3 max-w-sm mx-auto">
                {[">", "=", "<"].map((s) => (
                  <button
                    key={s}
                    type="button"
                    onClick={() => {
                      setCompareSign(s);
                      if (s === "<") playCorrectSound();
                      else playWrongSound();
                    }}
                    className={`py-2.5 rounded-2xl border border-b-[3px] font-black text-2xl transition-colors ${
                      compareSign === s
                        ? "bg-[#16A34A] border-[#15803D] text-white"
                        : "bg-white border-[#DCECE1] hover:bg-[#EBF9EF] text-[#14261C]"
                    }`}
                  >
                    {s}
                  </button>
                ))}
              </div>
            </div>
          )}

          {/* Mode 4: Classic MCQ */}
          {demoMode === "mcq" && (
            <>
              <div className="qmath-prompt-math text-xl sm:text-2xl font-semibold text-[#14261C] text-center sm:text-left">
                Tính kết quả phép nhân: <MathText text="$1{,}2 \times 2{,}8$" />
              </div>

              <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
                {SAMPLE_OPTIONS.map((opt) => {
                  const selected = picked === opt.id;
                  const stateCls = selected
                    ? opt.id === "C"
                      ? "bg-[#EBF9EF] border-[#16A34A] text-[#14532D] ring-2 ring-[#16A34A]/20"
                      : "bg-[#FEF9C3] border-[#FACC15] text-[#854D0E]"
                    : "bg-[#F7FBF8] border-[#DCECE1] hover:bg-white hover:border-[#16A34A] text-[#14261C]";
                  return (
                    <motion.button
                      key={opt.id}
                      type="button"
                      whileTap={{ scale: 0.97 }}
                      onClick={() => {
                        setPicked(opt.id);
                        if (opt.id === "C") playCorrectSound();
                        else playWrongSound();
                      }}
                      className={`qmath-option-math flex items-center gap-3 px-4 py-3.5 rounded-2xl border transition-all duration-300 ${stateCls}`}
                    >
                      <span className="w-7 h-7 rounded-full bg-white border border-[#DCECE1] text-[#4B6356] font-bold text-xs flex items-center justify-center shrink-0">
                        {opt.id}
                      </span>
                      <span className="text-lg font-semibold">
                        <MathText text={opt.label} />
                      </span>
                    </motion.button>
                  );
                })}
              </div>
            </>
          )}
        </motion.div>
      </section>

      {/* =====================================================================
          2. SUPERHI CATALOG PANEL: Soft Rounded Container + 3 Slightly Rotated Cards
         ===================================================================== */}
      <section className="max-w-5xl w-full mx-auto px-4 sm:px-6 py-8 sm:py-12">
        <div className="bg-[#EBF9EF] rounded-[32px] p-6 sm:p-10 space-y-8 border border-[#DCECE1]">
          <div className="flex flex-wrap items-end justify-between gap-4">
            <div className="space-y-1.5">
              <h2 className="text-2xl sm:text-3xl font-bold text-[#14261C] tracking-tight">
                {formatVnText("Khám phá lộ trình Toán Lớp 5")}
              </h2>
              <p className="text-sm sm:text-base text-[#4B6356]">
                {formatVnText(
                  "Chia rõ 2 học kỳ riêng biệt (Học kỳ 1 · Tập 1 & Học kỳ 2 · Tập 2) bám sát SGK Toán Lớp 5 thống nhất của Bộ GD&ĐT."
                )}
              </p>
            </div>
            <Link
              href="/toan-lop-5"
              className="inline-flex items-center gap-1.5 px-5 py-2.5 rounded-full bg-[#16A34A] hover:bg-[#15803D] text-white text-sm font-semibold transition-colors duration-300"
            >
              Xem đủ 8 chương <ArrowRight className="w-4 h-4" />
            </Link>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-5 sm:gap-6">
            {/* Card 1: Crisp White, slightly tilted left */}
            <article className="bg-white rounded-[24px] p-6 border border-[#DCECE1] flex flex-col justify-between gap-6 md:-rotate-1 hover:rotate-0 hover:-translate-y-1 transition-all duration-300">
              <div className="space-y-3">
                <span className="inline-block px-3 py-1 rounded-full text-xs font-semibold bg-[#EBF9EF] text-[#15803D]">
                  Cơ bản · Thực hành
                </span>
                <h3 className="text-2xl font-bold text-[#14261C] leading-snug">
                  {formatVnText("Phân số & Số thập phân")}
                </h3>
                <p className="text-sm text-[#4B6356] leading-relaxed">
                  {formatVnText(
                    "Nắm chắc 4 phép tính, so sánh và bài toán tỉ số phần trăm kèm hình minh họa trực quan."
                  )}
                </p>
              </div>
              <Link
                href="/toan-lop-5"
                className="self-start inline-flex items-center gap-1.5 px-4 py-2 rounded-full bg-[#F7FBF8] hover:bg-[#EBF9EF] border border-[#DCECE1] text-sm font-semibold text-[#14261C] transition-colors"
              >
                Xem bài học <ArrowRight className="w-3.5 h-3.5" />
              </Link>
            </article>

            {/* Card 2: Signature Green Card with Exam Duration Color Convention */}
            <article className="bg-[#16A34A] text-white rounded-[24px] p-6 flex flex-col justify-between gap-6 hover:-translate-y-1 transition-all duration-300">
              <div className="space-y-3">
                <div className="flex flex-wrap gap-1.5">
                  <span className="px-2.5 py-0.5 rounded-full text-[11px] font-semibold bg-[#22C55E] text-white border border-white/30">
                    15 phút
                  </span>
                  <span className="px-2.5 py-0.5 rounded-full text-[11px] font-semibold bg-[#166534] text-white">
                    30 phút
                  </span>
                  <span className="px-2.5 py-0.5 rounded-full text-[11px] font-semibold bg-[#14261C] text-white">
                    45–60 phút
                  </span>
                </div>
                <h3 className="text-2xl font-bold leading-snug">
                  {formatVnText("Phòng thi thử 3 cấp độ")}
                </h3>
                <p className="text-sm text-white/90 leading-relaxed">
                  {formatVnText(
                    "Rèn phản xạ và phân bổ thời gian chuẩn phòng thi, tự lưu bài làm và chữa chi tiết từng câu sai sau khi nộp."
                  )}
                </p>
              </div>
              <Link
                href="/kiem-tra"
                className="self-start inline-flex items-center gap-1.5 px-4 py-2 rounded-full bg-white hover:bg-[#EBF9EF] text-sm font-semibold text-[#14261C] transition-colors"
              >
                Vào phòng thi <ArrowRight className="w-3.5 h-3.5" />
              </Link>
            </article>

            {/* Card 3: Soft Mint, slightly tilted right */}
            <article className="bg-[#DCFCE7] rounded-[24px] p-6 border border-[#BBF7D0] flex flex-col justify-between gap-6 md:rotate-1 hover:rotate-0 hover:-translate-y-1 transition-all duration-300">
              <div className="space-y-3">
                <span className="inline-block px-3 py-1 rounded-full text-xs font-semibold bg-white text-[#15803D]">
                  Tư duy &amp; Nâng cao
                </span>
                <h3 className="text-2xl font-bold text-[#14261C] leading-snug">
                  {formatVnText("Hình học & Chuyển động đều")}
                </h3>
                <p className="text-sm text-[#355243] leading-relaxed">
                  {formatVnText(
                    "Tính diện tích hình thang, hình tròn, thể tích hình khối và giải toán vận tốc – quãng đường – thời gian."
                  )}
                </p>
              </div>
              <Link
                href="/toan-lop-5"
                className="self-start inline-flex items-center gap-1.5 px-4 py-2 rounded-full bg-white hover:bg-[#14261C] hover:text-white text-sm font-semibold text-[#14261C] transition-colors"
              >
                Khám phá ngay <ArrowRight className="w-3.5 h-3.5" />
              </Link>
            </article>
          </div>
        </div>
      </section>

      {/* =====================================================================
          3. SUPERHI "THE QMATH WAY": Stacked Rounded Split-Panel Feature Banners
         ===================================================================== */}
      <section className="max-w-5xl w-full mx-auto px-4 sm:px-6 py-12 sm:py-16 space-y-8">
        <div className="text-center max-w-2xl mx-auto space-y-2">
          <h2 className="text-3xl sm:text-4xl font-bold text-[#14261C] tracking-tight">
            {formatVnText("Cách QMath giúp con học vui & chắc kiến thức")}
          </h2>
          <p className="text-[#4B6356] text-base">
            {formatVnText(
              "Mỗi chi tiết đều tối giản để con tập trung trọn vẹn vào bài toán và thấy rõ sự tiến bộ mỗi ngày."
            )}
          </p>
        </div>

        <div className="space-y-5">
          {/* Split Banner 1: 3-Stage Learning Path */}
          <div className="grid grid-cols-1 md:grid-cols-[0.95fr_1.05fr] rounded-[28px] overflow-hidden border border-[#DCECE1] bg-white">
            <div className="bg-[#DCFCE7] p-8 flex items-center justify-center relative overflow-hidden min-h-[220px]">
              {/* Geometric step visual */}
              <div className="relative z-10 w-full max-w-xs space-y-2.5">
                {[
                  { step: "01", title: "Cơ bản", desc: "Hiểu quy tắc & công thức", active: true },
                  { step: "02", title: "Thực hành", desc: "Bài toán đời sống gần gũi", active: true },
                  { step: "03", title: "Nâng cao", desc: "Tư duy logic & ôn vào lớp 6", active: false },
                ].map((item) => (
                  <div
                    key={item.step}
                    className="flex items-center gap-3 px-4 py-3 rounded-2xl bg-white border border-[#BBF7D0]"
                  >
                    <span
                      className={`w-8 h-8 rounded-full text-xs font-bold flex items-center justify-center shrink-0 ${
                        item.active
                          ? "bg-[#16A34A] text-white"
                          : "bg-[#EBF9EF] text-[#15803D]"
                      }`}
                    >
                      {item.step}
                    </span>
                    <div>
                      <div className="text-sm font-bold text-[#14261C]">{item.title}</div>
                      <div className="text-xs text-[#4B6356]">{item.desc}</div>
                    </div>
                  </div>
                ))}
              </div>
            </div>
            <div className="p-7 sm:p-10 flex flex-col justify-center space-y-4">
              <div className="w-10 h-10 rounded-full bg-[#16A34A] text-white flex items-center justify-center">
                <BookOpen className="w-5 h-5" />
              </div>
              <h3 className="text-2xl sm:text-3xl font-bold text-[#14261C] leading-tight">
                Lộ trình 3 chặng rõ ràng, không áp lực
              </h3>
              <p className="text-[15px] text-[#4B6356] leading-relaxed">
                Mỗi bài học đi từ dễ đến khó với chữ số toán học to rõ. Câu làm sai được đưa về cuối bài để con tự sửa lại nhẹ nhàng cho đến khi nắm chắc.
              </p>
              <div className="pt-1">
                <Link
                  href="/toan-lop-5"
                  className="inline-flex items-center gap-2 px-5 py-2.5 rounded-full bg-[#F7FBF8] hover:bg-[#EBF9EF] border border-[#DCECE1] text-sm font-semibold text-[#14261C] transition-colors"
                >
                  Xem mục lục 8 chương <ArrowRight className="w-4 h-4 text-[#16A34A]" />
                </Link>
              </div>
            </div>
          </div>

          {/* Split Banner 2: Panda Pipo Step-by-Step Tutor */}
          <div className="grid grid-cols-1 md:grid-cols-[1.05fr_0.95fr] rounded-[28px] overflow-hidden border border-[#DCECE1] bg-white">
            <div className="p-7 sm:p-10 flex flex-col justify-center space-y-4 order-2 md:order-1">
              <div className="w-10 h-10 rounded-full bg-[#16A34A] text-white flex items-center justify-center">
                <Sparkles className="w-5 h-5" />
              </div>
              <h3 className="text-2xl sm:text-3xl font-bold text-[#14261C] leading-tight">
                Gia sư Gấu Trúc Pipo gợi mở từng bước
              </h3>
              <p className="text-[15px] text-[#4B6356] leading-relaxed">
                Thay vì đưa sẵn đáp án, Pipo đặt câu hỏi nhỏ giúp con nhận ra dữ kiện quan trọng, tự thực hiện phép tính trung gian và nhớ lâu cách làm.
              </p>
              <div className="pt-1">
                <a
                  href="#dang-nhap-nhanh"
                  className="inline-flex items-center gap-2 px-5 py-2.5 rounded-full bg-[#F7FBF8] hover:bg-[#EBF9EF] border border-[#DCECE1] text-sm font-semibold text-[#14261C] transition-colors"
                >
                  Trò chuyện cùng Pipo <ArrowRight className="w-4 h-4 text-[#16A34A]" />
                </a>
              </div>
            </div>
            <div className="bg-[#EBF9EF] p-8 flex items-center justify-center order-1 md:order-2 min-h-[220px]">
              <div className="w-full max-w-xs space-y-3">
                <div className="flex items-center gap-3">
                  <MascotPanda size={56} mood="happy" hatKey="hat_explorer" />
                  <div className="px-4 py-2.5 rounded-2xl rounded-tl-sm bg-white border border-[#DCECE1] text-sm text-[#14261C]">
                    Trước tiên, con thử đổi <strong>25%</strong> sang phân số tối giản xem nhé!
                  </div>
                </div>
                <div className="ml-10 px-4 py-2.5 rounded-2xl rounded-tr-sm bg-[#16A34A] text-white text-sm font-medium">
                  Dạ là 1/4 phải không Pipo?
                </div>
                <div className="flex items-center gap-2 text-xs font-semibold text-[#15803D] pl-2">
                  <CheckCircle2 className="w-4 h-4" /> Đúng rồi! Giờ con chỉ cần lấy 80 chia cho 4 thôi.
                </div>
              </div>
            </div>
          </div>

          {/* Split Banner 3: Parent Companion & Real-World Rewards */}
          <div className="grid grid-cols-1 md:grid-cols-[0.95fr_1.05fr] rounded-[28px] overflow-hidden border border-[#DCECE1] bg-white">
            <div className="bg-[#F4FAF6] p-8 flex items-center justify-center min-h-[220px]">
              <div className="w-full max-w-xs bg-white rounded-3xl border border-[#DCECE1] p-5 space-y-3.5 shadow-sm">
                <div className="flex items-center justify-between">
                  <span className="px-3 py-1 rounded-full text-xs font-semibold bg-[#FEF9C3] text-[#854D0E] border border-[#FACC15]">
                    Phụ huynh đồng hành
                  </span>
                  <span className="text-xs font-bold text-[#15803D] inline-flex items-center gap-1">
                    <Star className="w-3.5 h-3.5 fill-[#16A34A] text-[#16A34A]" /> 145 / 200 Sao
                  </span>
                </div>
                <div className="space-y-1">
                  <div className="font-bold text-base text-[#14261C]">Quà thực tế: 1 ly kem mát lạnh</div>
                  <p className="text-xs text-[#4B6356]">Hoàn thành thêm 2 bài luyện tập để đổi quà cùng Ba/Mẹ.</p>
                </div>
                <div className="h-2.5 w-full rounded-full bg-[#EBF3ED] overflow-hidden">
                  <div className="h-full w-[72%] rounded-full bg-[#16A34A]" />
                </div>
              </div>
            </div>
            <div className="p-7 sm:p-10 flex flex-col justify-center space-y-4">
              <div className="w-10 h-10 rounded-full bg-[#16A34A] text-white flex items-center justify-center">
                <Gift className="w-5 h-5" />
              </div>
              <h3 className="text-2xl sm:text-3xl font-bold text-[#14261C] leading-tight">
                Ba/Mẹ theo sát tiến độ &amp; trao quà thực tế
              </h3>
              <p className="text-[15px] text-[#4B6356] leading-relaxed">
                Phụ huynh xem báo cáo từng chương, giao bài tập mục tiêu và tự tạo phần thưởng ngoài đời thật để con dùng Sao Vàng đổi quà — tạo động lực học tự giác mỗi ngày.
              </p>
              <div className="pt-1">
                <Link
                  href="/dang-nhap"
                  className="inline-flex items-center gap-2 px-5 py-2.5 rounded-full bg-[#F7FBF8] hover:bg-[#EBF9EF] border border-[#DCECE1] text-sm font-semibold text-[#14261C] transition-colors"
                >
                  Mở cổng Phụ huynh <ArrowRight className="w-4 h-4 text-[#16A34A]" />
                </Link>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* =====================================================================
          4. SUPERHI WIDE ROUNDED BANNER WITH EMBEDDED LOGIN PANEL
             (Section 667 inspired: vivid green panel framed by geometric shapes)
         ===================================================================== */}
      <section id="dang-nhap-nhanh" className="max-w-5xl w-full mx-auto px-4 sm:px-6 py-8 sm:py-12 scroll-mt-20">
        <div className="relative rounded-[32px] bg-[#15803D] text-white p-6 sm:p-10 lg:p-12 overflow-hidden">
          {/* Flat geometric shapes framing the banner */}
          <div aria-hidden="true" className="pointer-events-none select-none absolute inset-0">
            <div className="absolute -left-16 -top-16 w-48 h-48 rounded-full bg-[#22C55E]/35" />
            <div className="absolute left-12 bottom-6 w-20 h-20 rounded-2xl rotate-12 bg-[#166534]/70" />
            <div className="absolute right-8 -top-10 w-36 h-36 rounded-full border-[12px] border-white/15" />
            <div className="hidden lg:block absolute left-[44%] top-8 w-8 h-8 rounded-lg rotate-45 bg-[#FACC15]" />
          </div>

          <div className="relative z-10 grid grid-cols-1 lg:grid-cols-[1fr_0.95fr] gap-8 lg:gap-12 items-center">
            <div className="space-y-5">
              <div className="inline-flex items-center gap-2.5 bg-white/12 px-4 py-1.5 rounded-full text-sm font-medium">
                <MascotPanda size={28} mood="celebrate" />
                <span>Sẵn sàng vào lớp cùng Pipo</span>
              </div>
              <h2 className="text-3xl sm:text-4xl font-bold leading-[1.15] tracking-tight">
                Đăng nhập ngay để lưu tiến độ &amp; tích Sao Vàng.
              </h2>
              <p className="text-white/90 text-base leading-relaxed max-w-md">
                Học sinh dùng tên đăng nhập dễ nhớ, Phụ huynh dùng email để theo dõi báo cáo và giao bài cho con.
              </p>
              <ul className="space-y-2.5 text-sm text-white/95 pt-1">
                <li className="flex items-center gap-2.5">
                  <CheckCircle2 className="w-4 h-4 text-[#DCFCE7] shrink-0" />
                  Đủ 32 bài học Toán Lớp 5 kèm bài luyện tập tương tác
                </li>
                <li className="flex items-center gap-2.5">
                  <ClipboardCheck className="w-4 h-4 text-[#DCFCE7] shrink-0" />
                  Kho đề kiểm tra 15, 30, 45–60 phút có chấm &amp; chữa bài
                </li>
              </ul>
            </div>

            {/* Crisp Rounded White Login Panel */}
            <div className="bg-white rounded-[28px] p-6 sm:p-7 text-[#14261C] shadow-[0_18px_48px_rgba(0,0,0,0.16)]">
              <div className="mb-4">
                <h3 className="text-xl font-bold text-[#14261C]">Đăng nhập QMath</h3>
                <p className="text-xs text-[#4B6356] mt-0.5">
                  Chọn vai trò hoặc nhấn tài khoản mẫu bên dưới để dùng thử ngay.
                </p>
              </div>
              <LoginPanel compact />
            </div>
          </div>
        </div>
      </section>

      {/* =====================================================================
          5. SUPERHI FAQ ACCORDION PANEL (Section 661)
         ===================================================================== */}
      <section className="max-w-5xl w-full mx-auto px-4 sm:px-6 py-8 sm:py-12">
        <div className="bg-[#EBF9EF] rounded-[32px] p-6 sm:p-10 border border-[#DCECE1] space-y-6">
          <h2 className="text-3xl sm:text-4xl font-bold text-[#14261C] tracking-tight">
            Câu hỏi thường gặp
          </h2>

          <div className="space-y-3">
            {FAQS.map((item, idx) => {
              const isOpen = openFaq === idx;
              return (
                <div
                  key={item.q}
                  className="bg-white rounded-2xl border border-[#DCECE1] overflow-hidden transition-colors"
                >
                  <button
                    type="button"
                    onClick={() => setOpenFaq(isOpen ? -1 : idx)}
                    className="w-full px-5 sm:px-6 py-4 sm:py-5 flex items-center justify-between gap-4 text-left"
                  >
                    <span className="font-semibold text-base text-[#14261C]">{formatVnText(item.q)}</span>
                    <span
                      className={`w-8 h-8 rounded-full flex items-center justify-center shrink-0 transition-colors duration-300 ${
                        isOpen
                          ? "bg-[#16A34A] text-white"
                          : "bg-[#F4FAF6] text-[#14261C]"
                      }`}
                    >
                      {isOpen ? <Minus className="w-4 h-4" /> : <Plus className="w-4 h-4" />}
                    </span>
                  </button>
                  <AnimatePresence initial={false}>
                    {isOpen && (
                      <motion.div
                        initial={{ height: 0, opacity: 0 }}
                        animate={{ height: "auto", opacity: 1 }}
                        exit={{ height: 0, opacity: 0 }}
                        transition={{ duration: 0.25, ease: EASE_SUPERHI }}
                        className="overflow-hidden"
                      >
                        <div className="px-5 sm:px-6 pb-5 text-[15px] text-[#4B6356] leading-relaxed border-t border-[#F1F8F3] pt-3.5">
                          {formatVnText(item.a)}
                        </div>
                      </motion.div>
                    )}
                  </AnimatePresence>
                </div>
              );
            })}
          </div>
        </div>
      </section>

      <footer className="mt-auto border-t border-[#DCECE1] bg-white py-8 px-4 sm:px-6">
        <div className="max-w-5xl mx-auto flex flex-col sm:flex-row items-center justify-between gap-4 text-sm text-[#4B6356]">
          <div className="flex items-center gap-2.5 font-semibold text-[#14261C]">
            <MascotPanda size={28} mood="happy" />
            <span>QMath — Học Toán Lớp 5 cùng Gấu Trúc Pipo</span>
          </div>
          <div className="flex items-center gap-5">
            <Link href="/toan-lop-5" className="hover:text-[#16A34A] transition-colors">
              Chương trình Lớp 5
            </Link>
            <Link href="/kiem-tra" className="hover:text-[#16A34A] transition-colors">
              Đề kiểm tra
            </Link>
            <Link href="/dang-nhap" className="hover:text-[#16A34A] transition-colors">
              Đăng nhập
            </Link>
          </div>
        </div>
      </footer>
    </div>
  );
}
