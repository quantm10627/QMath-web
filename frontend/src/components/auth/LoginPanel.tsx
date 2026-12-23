"use client";

import React, { useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { ArrowRight, Eye, EyeOff, User, Users } from "lucide-react";
import { defaultRouteForRole, useAuth } from "@/lib/auth-context";

interface LoginPanelProps {
  compact?: boolean;
  onSuccessRedirect?: boolean;
}

export function LoginPanel({ compact = false }: LoginPanelProps) {
  const { login } = useAuth();
  const router = useRouter();
  const [tab, setTab] = useState<"student" | "adult">("student");
  const [identifier, setIdentifier] = useState("");
  const [password, setPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);

  const handleLogin = async (idVal: string, pwVal: string) => {
    setError(null);
    setSubmitting(true);
    try {
      const user = await login(idVal, pwVal);
      router.push(defaultRouteForRole(user.role));
    } catch (err: any) {
      setError(err?.message || "Tên đăng nhập hoặc mật khẩu chưa đúng.");
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className={compact ? "space-y-4" : "space-y-5"}>
      {/* Pill Role Switcher — Green for Student, Surgical Yellow highlight for Parent */}
      <div className="grid grid-cols-2 gap-1.5 p-1 bg-[#F1F8F3] rounded-full border border-[#DCECE1]">
        <button
          type="button"
          onClick={() => {
            setTab("student");
            setIdentifier("");
            setError(null);
          }}
          className={`py-2 px-3 rounded-full font-semibold text-sm flex items-center justify-center gap-1.5 transition-all duration-300 ${
            tab === "student"
              ? "bg-[#16A34A] text-white shadow-sm"
              : "text-[#4B6356] hover:text-[#14261C]"
          }`}
        >
          <User className="w-4 h-4" /> Học sinh
        </button>
        <button
          type="button"
          onClick={() => {
            setTab("adult");
            setIdentifier("");
            setError(null);
          }}
          className={`py-2 px-3 rounded-full font-semibold text-sm flex items-center justify-center gap-1.5 transition-all duration-300 ${
            tab === "adult"
              ? "bg-[#FEF9C3] text-[#854D0E] border border-[#FACC15] shadow-sm"
              : "text-[#4B6356] hover:text-[#14261C]"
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
        className="space-y-3.5"
      >
        <div>
          <label className="block text-xs font-semibold uppercase tracking-wide text-[#4B6356] mb-1.5">
            {tab === "student" ? "Tên đăng nhập của bé" : "Email phụ huynh"}
          </label>
          <input
            type={tab === "student" ? "text" : "email"}
            required
            value={identifier}
            onChange={(e) => setIdentifier(e.target.value)}
            placeholder={tab === "student" ? "Ví dụ: be_minh" : "Ví dụ: phuhuynh@qmath.vn"}
            className="w-full px-4 py-3 rounded-2xl bg-[#F7FBF8] border border-[#DCECE1] focus:bg-white focus:border-[#16A34A] focus:outline-none text-[15px] text-[#14261C] placeholder:text-[#8AA394] transition-colors"
          />
        </div>

        <div>
          <div className="flex items-center justify-between mb-1.5">
            <label className="block text-xs font-semibold uppercase tracking-wide text-[#4B6356]">
              Mật khẩu
            </label>
            <Link
              href="/quen-mat-khau"
              className="text-xs font-medium text-[#4B6356] hover:text-[#16A34A] transition-colors"
            >
              Quên mật khẩu?
            </Link>
          </div>
          <div className="relative">
            <input
              type={showPassword ? "text" : "password"}
              required
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="Nhập mật khẩu..."
              className="w-full pl-4 pr-11 py-3 rounded-2xl bg-[#F7FBF8] border border-[#DCECE1] focus:bg-white focus:border-[#16A34A] focus:outline-none text-[15px] text-[#14261C] placeholder:text-[#8AA394] transition-colors"
            />
            <button
              type="button"
              aria-label={showPassword ? "Ẩn mật khẩu" : "Hiện mật khẩu"}
              onClick={() => setShowPassword((prev) => !prev)}
              className="absolute right-3 top-1/2 -translate-y-1/2 p-1.5 text-[#526B5D] hover:text-[#14261C] transition-colors"
            >
              {showPassword ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
            </button>
          </div>
        </div>

        {error && (
          <div className="px-3.5 py-2.5 rounded-2xl bg-[#FEF9C3] border border-[#FACC15] text-[#854D0E] text-sm font-medium">
            {error}
          </div>
        )}

        <button
          type="submit"
          disabled={submitting}
          className="w-full py-3.5 px-6 rounded-full bg-[#16A34A] hover:bg-[#15803D] active:scale-[0.99] text-white font-semibold text-[15px] inline-flex items-center justify-center gap-2 transition-all duration-300 disabled:opacity-50"
        >
          {submitting ? "Đang đăng nhập..." : "Vào lớp học ngay"}
          <ArrowRight className="w-4 h-4" />
        </button>
      </form>

      <div className="flex items-center justify-between text-sm text-[#4B6356] pt-0.5">
        <span>Chưa có tài khoản?</span>
        <Link href="/dang-ky" className="text-[#16A34A] font-semibold hover:underline">
          Đăng ký miễn phí →
        </Link>
      </div>

      {/* Compact 1-tap Demo Accounts */}
      <div className="pt-3.5 border-t border-[#EBF3ED] space-y-2">
        <div className="text-[11px] font-semibold uppercase tracking-wide text-[#5E7869]">
          Trải nghiệm nhanh tài khoản mẫu
        </div>
        <div className="grid grid-cols-3 gap-2">
          <button
            type="button"
            disabled={submitting}
            onClick={() => handleLogin("be_minh", "123456")}
            className="px-3 py-2 rounded-2xl bg-[#F7FBF8] border border-[#DCECE1] hover:border-[#16A34A] hover:bg-[#EBF9EF] text-left transition-colors"
          >
            <div className="font-semibold text-xs text-[#15803D]">Học sinh</div>
            <div className="text-[11px] text-[#5E7869] truncate">be_minh</div>
          </button>
          <button
            type="button"
            disabled={submitting}
            onClick={() => handleLogin("phuhuynh@qmath.vn", "123456")}
            className="px-3 py-2 rounded-2xl bg-[#FEF9C3]/75 border border-[#FACC15] hover:bg-[#FEF9C3] text-left transition-colors"
          >
            <div className="font-semibold text-xs text-[#854D0E]">Phụ huynh</div>
            <div className="text-[11px] text-[#6B5B2E] truncate">Mẹ Lan Anh</div>
          </button>
          <button
            type="button"
            disabled={submitting}
            onClick={() => handleLogin("admin@qmath.vn", "admin123")}
            className="px-3 py-2 rounded-2xl bg-[#F7FBF8] border border-[#DCECE1] hover:border-[#14261C] text-left transition-colors"
          >
            <div className="font-semibold text-xs text-[#14261C]">Quản trị</div>
            <div className="text-[11px] text-[#5E7869] truncate">Admin</div>
          </button>
        </div>
      </div>
    </div>
  );
}
