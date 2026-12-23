"use client";

import React, { useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { PublicHeader } from "@/components/layout/PublicHeader";
import { MascotPanda } from "@/components/ui/MascotPanda";
import { QButton } from "@/components/ui/QButton";
import { defaultRouteForRole, useAuth } from "@/lib/auth-context";

export default function RegisterPage() {
  const { registerStudent, registerParent } = useAuth();
  const router = useRouter();
  const [role, setRole] = useState<"student" | "parent">("student");
  const [fullName, setFullName] = useState("");
  const [username, setUsername] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [textbook, setTextbook] = useState<"KNTT" | "CTST" | "CD">("KNTT");
  const [error, setError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);

  const onSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setSubmitting(true);
    try {
      const user =
        role === "student"
          ? await registerStudent({ username, password, full_name: fullName, preferred_textbook: textbook })
          : await registerParent({ email, password, full_name: fullName });
      router.push(defaultRouteForRole(user.role));
    } catch (err: any) {
      setError(err?.message || "Đăng ký chưa thành công.");
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="min-h-screen bg-[#F7FAF7]">
      <PublicHeader />
      <main className="max-w-md mx-auto px-4 py-10">
        <div className="q-card p-7 sm:p-8 space-y-5">
          <div className="text-center space-y-2">
            <div className="flex justify-center">
              <MascotPanda size={80} mood="celebrate" />
            </div>
            <h1 className="text-2xl font-bold text-[#18221D]">Tạo tài khoản QMath</h1>
          </div>

          <div className="grid grid-cols-2 gap-1.5 p-1 bg-[#EFF5F0] rounded-2xl">
            <button
              type="button"
              onClick={() => setRole("student")}
              className={`py-2.5 rounded-xl font-semibold text-sm transition-all ${
                role === "student" ? "bg-white text-[#16A34A] shadow-sm" : "text-[#52635A]"
              }`}
            >
              Học sinh
            </button>
            <button
              type="button"
              onClick={() => setRole("parent")}
              className={`py-2.5 rounded-xl font-semibold text-sm transition-all ${
                role === "parent" ? "bg-[#FEF9C3] text-[#854D0E] border border-[#FACC15] shadow-sm" : "text-[#52635A]"
              }`}
            >
              Phụ huynh
            </button>
          </div>

          <form onSubmit={onSubmit} className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-[#18221D] mb-1">
                {role === "student" ? "Tên của bé" : "Họ tên Phụ huynh"}
              </label>
              <input
                required
                value={fullName}
                onChange={(e) => setFullName(e.target.value)}
                placeholder={role === "student" ? "Ví dụ: Bé Nam" : "Ví dụ: Nguyễn Văn Hùng"}
                className="w-full px-4 py-3 rounded-2xl border border-[#DCE7DE] focus:border-[#16A34A] focus:outline-none"
              />
            </div>

            {role === "student" ? (
              <>
                <div>
                  <label className="block text-sm font-medium text-[#18221D] mb-1">
                    Tên đăng nhập (không dấu)
                  </label>
                  <input
                    required
                    value={username}
                    onChange={(e) => setUsername(e.target.value)}
                    placeholder="Ví dụ: be_nam_5a"
                    className="w-full px-4 py-3 rounded-2xl border border-[#DCE7DE] focus:border-[#16A34A] focus:outline-none"
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-[#18221D] mb-1">Bộ sách giáo khoa</label>
                  <select
                    value={textbook}
                    onChange={(e) => setTextbook(e.target.value as any)}
                    className="w-full px-4 py-3 rounded-2xl border border-[#DCE7DE] bg-white font-medium"
                  >
                    <option value="KNTT">Kết nối tri thức với cuộc sống</option>
                    <option value="CTST">Chân trời sáng tạo</option>
                    <option value="CD">Cánh Diều</option>
                  </select>
                </div>
              </>
            ) : (
              <div>
                <label className="block text-sm font-medium text-[#18221D] mb-1">Email Phụ huynh</label>
                <input
                  type="email"
                  required
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  placeholder="Ví dụ: ba_nam@gmail.com"
                  className="w-full px-4 py-3 rounded-2xl border border-[#DCE7DE] focus:border-[#16A34A] focus:outline-none"
                />
              </div>
            )}

            <div>
              <label className="block text-sm font-medium text-[#18221D] mb-1">Mật khẩu</label>
              <input
                type="password"
                required
                minLength={role === "student" ? 4 : 6}
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                placeholder={role === "student" ? "Từ 4 ký tự trở lên" : "Từ 6 ký tự trở lên"}
                className="w-full px-4 py-3 rounded-2xl border border-[#DCE7DE] focus:border-[#16A34A] focus:outline-none"
              />
            </div>

            {error && (
              <div className="p-3 rounded-2xl bg-[#FEF9C3] border border-[#FACC15] text-[#854D0E] text-sm font-medium">
                {error}
              </div>
            )}

            <QButton type="submit" fullWidth size="lg" variant="emerald" disabled={submitting}>
              {submitting ? "Đang tạo tài khoản..." : "Tạo tài khoản"}
            </QButton>
          </form>

          <p className="text-center text-sm text-[#52635A]">
            Đã có tài khoản?{" "}
            <Link href="/dang-nhap" className="text-[#16A34A] font-semibold hover:underline">
              Đăng nhập
            </Link>
          </p>
        </div>
      </main>
    </div>
  );
}
