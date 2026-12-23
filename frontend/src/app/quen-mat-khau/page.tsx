"use client";

import React, { useState } from "react";
import Link from "next/link";
import { PublicHeader } from "@/components/layout/PublicHeader";
import { QButton } from "@/components/ui/QButton";
import { apiFetch } from "@/lib/api";

export default function ForgotPasswordPage() {
  const [email, setEmail] = useState("");
  const [msg, setMsg] = useState<string | null>(null);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    const res = await apiFetch("/auth/forgot-password", {
      method: "POST",
      body: JSON.stringify({ email }),
    });
    setMsg(res.message);
  };

  return (
    <div className="min-h-screen bg-[#F8FAFC]">
      <PublicHeader />
      <main className="max-w-md mx-auto px-4 py-12">
        <div className="q-card p-7 space-y-4">
          <h1 className="font-display font-black text-2xl text-slate-900">Khôi phục mật khẩu</h1>
          <p className="text-sm text-slate-600">
            Dành cho tài khoản Phụ huynh/Admin có email. (Tài khoản Học sinh có thể nhờ Phụ huynh hỗ trợ.)
          </p>
          <form onSubmit={handleSubmit} className="space-y-4">
            <input
              type="email"
              required
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="Nhập email đã đăng ký..."
              className="w-full px-4 py-3 rounded-2xl border border-[#DCECE1] focus:border-[#16A34A] focus:outline-none"
            />
            <QButton type="submit" fullWidth variant="sky">
              Gửi yêu cầu đặt lại mật khẩu
            </QButton>
          </form>
          {msg && <div className="p-3 rounded-2xl bg-emerald-50 border border-emerald-200 text-emerald-900 text-sm font-semibold">{msg}</div>}
          <Link href="/dang-nhap" className="block text-center text-sm font-bold text-slate-600 hover:text-emerald-600">
            ← Quay lại đăng nhập
          </Link>
        </div>
      </main>
    </div>
  );
}
