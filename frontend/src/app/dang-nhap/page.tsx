"use client";

import React, { useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { KeyRound, User, Users } from "lucide-react";
import { PublicHeader } from "@/components/layout/PublicHeader";
import { MascotPanda } from "@/components/ui/MascotPanda";
import { QButton } from "@/components/ui/QButton";
import { defaultRouteForRole, useAuth } from "@/lib/auth-context";

export default function LoginPage() {
  const { login } = useAuth();
  const router = useRouter();
  const [tab, setTab] = useState<"student" | "adult">("student");
  const [identifier, setIdentifier] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);

  const handleLogin = async (idVal: string, pwVal: string) => {
    setError(null);
    setSubmitting(true);
    try {
      const user = await login(idVal, pwVal);
      router.push(defaultRouteForRole(user.role));
    } catch (err: any) {
      setError(err?.message || "Đăng nhập chưa thành công.");
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="min-h-screen bg-[#F7FAF7]">
      <PublicHeader />
      <main className="max-w-md mx-auto px-4 py-12 space-y-6">
        <div className="q-card p-7 sm:p-8 space-y-6">
          <div className="text-center space-y-2">
            <div className="flex justify-center">
              <MascotPanda size={84} mood="happy" />
            </div>
            <h1 className="text-2xl font-bold text-[#18221D]">Đăng nhập QMath</h1>
            <p className="text-sm text-[#52635A]">
              Học sinh dùng tên đăng nhập, Phụ huynh dùng email.
            </p>
          </div>

          <div className="grid grid-cols-2 gap-1.5 p-1 bg-[#EFF5F0] rounded-2xl">
            <button
              type="button"
              onClick={() => {
                setTab("student");
                setIdentifier("");
              }}
              className={`py-2.5 rounded-xl font-semibold text-sm flex items-center justify-center gap-1.5 transition-all ${
                tab === "student" ? "bg-white text-[#16A34A] shadow-sm" : "text-[#52635A]"
              }`}
            >
              <User className="w-4 h-4" /> Học sinh
            </button>
            <button
              type="button"
              onClick={() => {
                setTab("adult");
                setIdentifier("");
              }}
              className={`py-2.5 rounded-xl font-semibold text-sm flex items-center justify-center gap-1.5 transition-all ${
                tab === "adult" ? "bg-[#FEF9C3] text-[#854D0E] border border-[#FACC15] shadow-sm" : "text-[#52635A]"
              }`}
            >
              <Users className="w-4 h-4" /> Phụ huynh
            </button>
          </div>

          <form
            onSubmit={(e) => {
              e.preventDefault();
              handleLogin(identifier, password);
            }}
            className="space-y-4"
          >
            <div>
              <label className="block text-sm font-medium text-[#18221D] mb-1.5">
                {tab === "student" ? "Tên đăng nhập của bé" : "Địa chỉ email"}
              </label>
              <input
                type={tab === "student" ? "text" : "email"}
                required
                value={identifier}
                onChange={(e) => setIdentifier(e.target.value)}
                placeholder={tab === "student" ? "Ví dụ: be_minh" : "Ví dụ: phuhuynh@qmath.vn"}
                className="w-full px-4 py-3 rounded-2xl border border-[#DCE7DE] focus:border-[#16A34A] focus:outline-none text-[15px]"
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-[#18221D] mb-1.5">Mật khẩu</label>
              <input
                type="password"
                required
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                placeholder="Nhập mật khẩu..."
                className="w-full px-4 py-3 rounded-2xl border border-[#DCE7DE] focus:border-[#16A34A] focus:outline-none text-[15px]"
              />
            </div>

            {error && (
              <div className="p-3 rounded-2xl bg-[#FEF9C3] border border-[#FACC15] text-[#854D0E] text-sm font-medium">
                {error}
              </div>
            )}

            <QButton type="submit" fullWidth size="lg" variant="emerald" disabled={submitting}>
              <KeyRound className="w-4 h-4" />
              {submitting ? "Đang đăng nhập..." : "Đăng nhập"}
            </QButton>
          </form>

          <div className="flex items-center justify-between text-sm text-[#52635A]">
            <Link href="/quen-mat-khau" className="hover:text-[#18221D]">
              Quên mật khẩu?
            </Link>
            <Link href="/dang-ky" className="text-[#16A34A] font-semibold hover:underline">
              Tạo tài khoản mới
            </Link>
          </div>
        </div>

        {/* Clean Quick Demo Access */}
        <div className="bg-white rounded-3xl border border-[#DCE7DE] p-5 space-y-3">
          <div className="text-xs font-semibold text-[#52635A]">Vào nhanh tài khoản dùng thử:</div>
          <div className="grid grid-cols-3 gap-2">
            <button
              type="button"
              onClick={() => handleLogin("be_minh", "123456")}
              className="p-2.5 rounded-2xl bg-[#F7FAF7] border border-[#DCE7DE] hover:border-[#16A34A] text-left transition-colors"
            >
              <div className="font-semibold text-xs text-[#16A34A]">Học sinh</div>
              <div className="text-[11px] text-[#52635A] mt-0.5">be_minh</div>
            </button>
            <button
              type="button"
              onClick={() => handleLogin("phuhuynh@qmath.vn", "123456")}
              className="p-2.5 rounded-2xl bg-[#FEF9C3]/70 border border-[#FACC15] hover:bg-[#FEF9C3] text-left transition-colors"
            >
              <div className="font-semibold text-xs text-[#854D0E]">Phụ huynh</div>
              <div className="text-[11px] text-[#52635A] mt-0.5">Mẹ Lan Anh</div>
            </button>
            <button
              type="button"
              onClick={() => handleLogin("admin@qmath.vn", "admin123")}
              className="p-2.5 rounded-2xl bg-[#F7FBF8] border border-[#DCECE1] hover:border-[#15803D] text-left transition-colors"
            >
              <div className="font-semibold text-xs text-[#15803D]">Quản trị</div>
              <div className="text-[11px] text-[#4B6356] mt-0.5">Admin</div>
            </button>
          </div>
        </div>
      </main>
    </div>
  );
}
