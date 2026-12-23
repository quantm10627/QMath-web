"use client";

import React, { useState } from "react";
import { Copy, Flame, Link2, Star, Trophy } from "lucide-react";
import { AppShell } from "@/components/layout/AppShell";
import { MascotPanda } from "@/components/ui/MascotPanda";
import { QButton } from "@/components/ui/QButton";
import { apiFetch } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";

export default function StudentProfilePage() {
  const { user } = useAuth();
  const [invite, setInvite] = useState<{ invite_code: string; expires_at: string } | null>(null);
  const [copied, setCopied] = useState(false);

  const generateCode = async () => {
    const res = await apiFetch("/auth/student/invite-code", { method: "POST" });
    setInvite(res);
    setCopied(false);
  };

  const copyCode = () => {
    if (!invite) return;
    navigator.clipboard?.writeText(invite.invite_code);
    setCopied(true);
  };

  const prof = user?.student_profile;

  return (
    <AppShell requiredRole="student">
      <div className="max-w-3xl mx-auto space-y-6">
        <div className="q-card p-6 sm:p-8 flex flex-col sm:flex-row items-center gap-6">
          <MascotPanda
            size={130}
            mood="happy"
            hatKey={prof?.equipped_hat_key}
            glassesKey={prof?.equipped_glasses_key}
            outfitKey={prof?.equipped_outfit_key}
            frameKey={prof?.equipped_frame_key}
            animate
          />
          <div className="space-y-2 text-center sm:text-left">
            <h1 className="font-display font-black text-3xl text-slate-900">{user?.full_name}</h1>
            <p className="text-sm font-semibold text-slate-500">
              Tên đăng nhập: <code className="bg-slate-100 px-2 py-0.5 rounded-lg">{user?.username}</code> • Toán Lớp 5 ({prof?.preferred_textbook})
            </p>
            <div className="flex flex-wrap justify-center sm:justify-start gap-3 pt-2">
              <span className="px-3.5 py-1.5 rounded-2xl bg-emerald-50 border border-emerald-200 font-display font-black text-sm text-emerald-800 flex items-center gap-1.5">
                <Trophy className="w-4 h-4" /> Cấp {prof?.level || 1} ({prof?.total_xp || 0} XP)
              </span>
              <span className="px-3.5 py-1.5 rounded-2xl bg-[#EBF9EF] border border-[#BCE5C9] font-display font-black text-sm text-[#15803D] flex items-center gap-1.5">
                <Star className="w-4 h-4 fill-[#16A34A]" /> {prof?.star_balance || 0} Sao Vàng
              </span>
              <span className="px-3.5 py-1.5 rounded-2xl bg-[#EBF9EF] border border-[#BCE5C9] font-bold text-sm text-[#15803D] flex items-center gap-1.5">
                <Flame className="w-4 h-4 text-[#15803D] fill-[#16A34A]" /> Chuỗi {prof?.current_streak || 0} ngày (Kỷ lục {prof?.longest_streak || 0})
              </span>
            </div>
          </div>
        </div>

        {/* 6-Char Parent Invite Code Generator */}
        <section className="q-card p-6 sm:p-8 space-y-4 border-[#BCE5C9] bg-[#EBF9EF]/40">
          <div className="flex items-start gap-3">
            <div className="w-11 h-11 rounded-2xl bg-[#16A34A] text-white flex items-center justify-center shrink-0">
              <Link2 className="w-6 h-6" />
            </div>
            <div>
              <h2 className="font-display font-black text-xl text-slate-900">
                Liên kết với Tài khoản Ba/Mẹ (Mã mời 6 ký tự)
              </h2>
              <p className="text-sm text-slate-600 mt-1">
                Tạo mã mời để Ba/Mẹ kết nối tài khoản, theo dõi tiến độ và tạo danh sách <strong>Quà Thực Tế</strong> cho con đổi Sao Vàng!
              </p>
            </div>
          </div>

          {invite ? (
            <div className="p-5 rounded-2xl bg-white border-2 border-[#16A34A] flex flex-wrap items-center justify-between gap-4">
              <div>
                <div className="text-xs font-bold text-[#4B6356]">Mã mời dùng 1 lần (có hiệu lực 24 giờ):</div>
                <div className="font-bold text-4xl tracking-widest text-[#15803D] mt-1">
                  {invite.invite_code}
                </div>
              </div>
              <QButton variant="sky" onClick={copyCode}>
                <Copy className="w-4 h-4" /> {copied ? "Đã sao chép!" : "Sao chép mã"}
              </QButton>
            </div>
          ) : (
            <QButton variant="sky" onClick={generateCode}>
              Tạo mã mời 6 ký tự cho Ba/Mẹ
            </QButton>
          )}
        </section>
      </div>
    </AppShell>
  );
}
