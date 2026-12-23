"use client";

import React from "react";
import { motion } from "framer-motion";
import { CheckCircle2, Sparkles } from "lucide-react";
import { PublicHeader } from "@/components/layout/PublicHeader";
import { LoginPanel } from "@/components/auth/LoginPanel";
import { MascotPanda } from "@/components/ui/MascotPanda";
import { PandaClassroomBackdrop } from "@/components/ui/PandaClassroomBackdrop";
import { formatVnText } from "@/lib/vn-text";

const EASE_SUPERHI = [0.22, 1, 0.36, 1] as const;

export default function LoginPage() {
  return (
    <div className="relative min-h-screen flex flex-col bg-[#EAF5EC] text-[#14261C] overflow-x-clip">
      <PublicHeader floating />

      <main className="relative flex-1 flex items-center justify-center px-4 sm:px-6 pt-24 pb-12">
        {/* Full-Screen Animated Bamboo Forest Classroom Background */}
        <PandaClassroomBackdrop variant="login" />

        <motion.div
          initial={{ opacity: 0, y: 14 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.45, ease: EASE_SUPERHI }}
          className="relative z-10 w-full max-w-3xl bg-white/90 backdrop-blur-xl rounded-[32px] border border-white/90 shadow-[0_20px_56px_rgba(20,38,28,0.14)] overflow-hidden grid grid-cols-1 md:grid-cols-[0.88fr_1.12fr]"
        >
          {/* Left: SuperHi Editorial Geometric Welcome Panel */}
          <div className="relative bg-[#EBF9EF] p-7 sm:p-9 flex flex-col justify-between gap-6 border-b md:border-b-0 md:border-r border-[#DCECE1] overflow-hidden">
            {/* Subtle graphic accents inside panel */}
            <div aria-hidden="true" className="pointer-events-none absolute -right-10 -bottom-10 w-40 h-40 rounded-full bg-[#DCFCE7]" />
            <div aria-hidden="true" className="pointer-events-none absolute right-8 top-8 w-8 h-8 rounded-lg rotate-12 bg-[#22C55E]/25" />

            <div className="relative z-10 space-y-5">
              <div className="w-20 h-20 rounded-3xl bg-white border border-[#DCECE1] shadow-sm flex items-center justify-center">
                <MascotPanda size={64} mood="happy" hatKey="hat_explorer" animate />
              </div>

              <div className="space-y-2">
                <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-semibold bg-white text-[#15803D] border border-[#DCECE1]">
                  <Sparkles className="w-3.5 h-3.5" /> Toán Lớp 5 · Chuẩn GDPT 2018
                </span>
                <h1 className="text-3xl font-bold text-[#14261C] leading-tight tracking-tight">
                  {formatVnText("Chào mừng trở lại với QMath!")}
                </h1>
                <p className="text-sm text-[#4B6356] leading-relaxed">
                  {formatVnText("Gấu Trúc Pipo đã chuẩn bị sẵn bài luyện tập và nhiệm vụ hôm nay cho con rồi.")}
                </p>
              </div>
            </div>

            <div className="relative z-10 space-y-2.5 text-sm text-[#355243]">
              <div className="flex items-center gap-2.5">
                <CheckCircle2 className="w-4 h-4 text-[#16A34A] shrink-0" />
                <span>Học sinh dùng tên đăng nhập ngắn gọn</span>
              </div>
              <div className="flex items-center gap-2.5">
                <CheckCircle2 className="w-4 h-4 text-[#16A34A] shrink-0" />
                <span>Phụ huynh dùng email xem báo cáo &amp; đổi quà</span>
              </div>
            </div>
          </div>

          {/* Right: Crisp SuperHi Form Panel */}
          <div className="p-7 sm:p-9 flex flex-col justify-center">
            <div className="mb-5">
              <h2 className="text-2xl font-bold text-[#14261C] tracking-tight">Đăng nhập</h2>
              <p className="text-sm text-[#4B6356] mt-1">
                Chọn vai trò Học sinh hoặc Phụ huynh để tiếp tục.
              </p>
            </div>
            <LoginPanel />
          </div>
        </motion.div>
      </main>
    </div>
  );
}
