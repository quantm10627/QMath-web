"use client";

import React from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { ArrowRight } from "lucide-react";
import { MascotPanda } from "@/components/ui/MascotPanda";
import { defaultRouteForRole, useAuth } from "@/lib/auth-context";

interface PublicHeaderProps {
  floating?: boolean;
}

export function PublicHeader({ floating = false }: PublicHeaderProps) {
  const { user } = useAuth();
  const pathname = usePathname();

  const navLinks = [
    { href: "/toan-lop-5", label: "Chương trình Lớp 5" },
    { href: "/kiem-tra", label: "Đề kiểm tra" },
  ];

  return (
    <header
      className={`${
        floating ? "fixed top-0 inset-x-0" : "sticky top-0"
      } z-50 px-4 sm:px-6 pt-3.5 pb-2 pointer-events-none`}
    >
      <div className="pointer-events-auto max-w-5xl mx-auto h-14 px-3 sm:px-5 rounded-full bg-white/82 backdrop-blur-md border border-white/90 shadow-[0_8px_28px_rgba(20,38,28,0.08)] flex items-center justify-between gap-4">
        <Link href="/" prefetch className="flex items-center gap-2.5 pl-1 group">
          <MascotPanda size={34} mood="happy" />
          <span className="font-bold text-lg tracking-tight text-[#14261C] group-hover:text-[#16A34A] transition-colors">
            QMath
          </span>
        </Link>

        <nav className="hidden md:flex items-center gap-1 text-sm font-medium text-[#355243]">
          {navLinks.map((link) => {
            const active = pathname === link.href || pathname.startsWith(link.href + "/");
            return (
              <Link
                key={link.href}
                href={link.href}
                prefetch
                className={`px-3.5 py-1.5 rounded-full transition-colors duration-300 ${
                  active
                    ? "bg-[#EBF9EF] text-[#15803D] font-semibold"
                    : "hover:bg-[#F4FAF6] hover:text-[#14261C]"
                }`}
              >
                {link.label}
              </Link>
            );
          })}
        </nav>

        <div className="flex items-center gap-2">
          {user ? (
            <Link
              href={defaultRouteForRole(user.role)}
              prefetch
              className="inline-flex items-center gap-1.5 px-4 py-2 rounded-full bg-[#16A34A] hover:bg-[#15803D] text-white text-sm font-semibold transition-colors duration-300"
            >
              Vào học ({user.full_name})
              <ArrowRight className="w-3.5 h-3.5" />
            </Link>
          ) : (
            <>
              <Link
                href="/dang-nhap"
                prefetch
                className={`px-4 py-2 rounded-full text-sm font-semibold transition-colors duration-300 ${
                  pathname === "/dang-nhap"
                    ? "bg-[#EBF9EF] text-[#15803D]"
                    : "text-[#14261C] hover:bg-[#F4FAF6]"
                }`}
              >
                Đăng nhập
              </Link>
              <Link
                href="/dang-ky"
                prefetch
                className="hidden sm:inline-flex items-center gap-1.5 px-4 py-2 rounded-full bg-[#16A34A] hover:bg-[#15803D] text-white text-sm font-semibold transition-colors duration-300"
              >
                Bắt đầu học
              </Link>
            </>
          )}
        </div>
      </div>
    </header>
  );
}
