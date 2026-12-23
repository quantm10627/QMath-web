"use client";

import React from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { MascotPanda } from "@/components/ui/MascotPanda";
import { QButton } from "@/components/ui/QButton";
import { defaultRouteForRole, useAuth } from "@/lib/auth-context";

export function PublicHeader() {
  const { user } = useAuth();
  const pathname = usePathname();

  const navLinks = [
    { href: "/toan-lop-5", label: "Chương trình Lớp 5" },
    { href: "/kiem-tra", label: "Đề kiểm tra" },
  ];

  return (
    <header className="sticky top-0 z-40 bg-white/90 backdrop-blur-md border-b border-[#DCECE1]">
      <div className="max-w-6xl mx-auto px-4 sm:px-6 h-16 flex items-center justify-between gap-4">
        <Link href="/" prefetch className="flex items-center gap-2.5">
          <MascotPanda size={40} mood="happy" />
          <span className="font-bold text-xl tracking-tight text-[#14261C]">QMath</span>
        </Link>

        <nav className="hidden md:flex items-center gap-7 text-sm font-medium text-[#4B6356]">
          {navLinks.map((link) => {
            const active = pathname === link.href || pathname.startsWith(link.href + "/");
            return (
              <Link
                key={link.href}
                href={link.href}
                prefetch
                className={`transition-colors ${
                  active ? "text-[#16A34A] font-semibold" : "hover:text-[#14261C]"
                }`}
              >
                {link.label}
              </Link>
            );
          })}
        </nav>

        <div className="flex items-center gap-2.5">
          {user ? (
            <Link href={defaultRouteForRole(user.role)} prefetch>
              <QButton size="sm" variant="emerald">
                Vào học ({user.full_name})
              </QButton>
            </Link>
          ) : (
            <>
              <Link href="/dang-nhap" prefetch>
                <QButton size="sm" variant="ghost">
                  Đăng nhập
                </QButton>
              </Link>
              <Link href="/dang-ky" prefetch className="hidden sm:inline-block">
                <QButton size="sm" variant="emerald">
                  Học ngay
                </QButton>
              </Link>
            </>
          )}
        </div>
      </div>
    </header>
  );
}
