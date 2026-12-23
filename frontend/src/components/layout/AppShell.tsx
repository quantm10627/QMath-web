"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import {
  BookOpen,
  ClipboardCheck,
  Flame,
  Gift,
  LayoutDashboard,
  LogOut,
  Map,
  ShieldCheck,
  Sparkles,
  Star,
  Trophy,
  UserCircle2,
} from "lucide-react";
import { clsx } from "clsx";
import { MascotPanda } from "@/components/ui/MascotPanda";
import { defaultRouteForRole, useAuth } from "@/lib/auth-context";

interface AppShellProps {
  requiredRole: "student" | "parent" | "admin";
  children: React.ReactNode;
  rightPanel?: React.ReactNode;
}

const STUDENT_NAV = [
  { href: "/hoc", label: "Học tập", icon: Map },
  { href: "/kiem-tra", label: "Kiểm tra", icon: ClipboardCheck },
  { href: "/nhiem-vu", label: "Nhiệm vụ", icon: Sparkles },
  { href: "/cua-hang", label: "Cửa hàng", icon: Gift },
  { href: "/xep-hang", label: "Xếp hạng", icon: Trophy },
  { href: "/ho-so", label: "Hồ sơ", icon: UserCircle2 },
];

const PARENT_NAV = [
  { href: "/phu-huynh", label: "Cổng Phụ huynh", icon: LayoutDashboard },
  { href: "/toan-lop-5", label: "Chương trình Lớp 5", icon: BookOpen },
];

const ADMIN_NAV = [
  { href: "/admin", label: "Quản trị học liệu", icon: ShieldCheck },
  { href: "/toan-lop-5", label: "Xem chương trình", icon: BookOpen },
];

export function AppShell({ requiredRole, children, rightPanel }: AppShellProps) {
  const { user, loading, logout } = useAuth();
  const router = useRouter();
  const pathname = usePathname();
  // Instant 0ms optimistic highlight while route transitions
  const [pendingHref, setPendingHref] = useState<string | null>(null);

  const navItems =
    requiredRole === "student" ? STUDENT_NAV : requiredRole === "parent" ? PARENT_NAV : ADMIN_NAV;

  // Clear pending state as soon as pathname updates
  useEffect(() => {
    setPendingHref(null);
  }, [pathname]);

  // Eagerly prefetch every dashboard route on mount so first click switches instantly!
  useEffect(() => {
    if (!user || user.role !== requiredRole) return;
    navItems.forEach((item) => {
      router.prefetch(item.href);
    });
  }, [user, requiredRole, router]);

  useEffect(() => {
    if (!loading) {
      if (!user) {
        router.replace("/dang-nhap");
      } else if (user.role !== requiredRole) {
        router.replace(defaultRouteForRole(user.role));
      }
    }
  }, [loading, user, requiredRole, router]);

  if (loading || !user || user.role !== requiredRole) {
    return (
      <div className="min-h-screen flex flex-col items-center justify-center gap-3 bg-[#F7FBF8]">
        <MascotPanda size={84} mood="thinking" animate />
        <p className="font-medium text-sm text-[#4B6356]">Đang mở góc học tập QMath...</p>
      </div>
    );
  }

  const prof = user.student_profile;
  const activeRoute = pendingHref || pathname;

  const handleLogout = async () => {
    await logout();
    router.push("/dang-nhap");
  };

  return (
    <div className="min-h-screen flex flex-col lg:flex-row bg-[#F7FBF8]">
      {/* Subtle Top Loading Progress Indicator during route switch */}
      {pendingHref && (
        <div className="fixed top-0 inset-x-0 h-1 bg-[#E6F4EA] z-50 overflow-hidden">
          <div className="h-full w-2/3 bg-[#16A34A] animate-pulse rounded-r-full" />
        </div>
      )}

      {/* Desktop Left Sidebar — Clean 90% White & Green */}
      <aside className="hidden lg:flex lg:w-60 lg:flex-col lg:fixed lg:inset-y-0 bg-white border-r border-[#DCECE1] px-3.5 py-6 z-30">
        <Link href={defaultRouteForRole(user.role)} prefetch className="flex items-center gap-2.5 px-2 mb-7">
          <MascotPanda
            size={42}
            mood="happy"
            hatKey={prof?.equipped_hat_key}
            glassesKey={prof?.equipped_glasses_key}
            outfitKey={prof?.equipped_outfit_key}
          />
          <div>
            <div className="font-bold text-xl text-[#14261C] leading-none">QMath</div>
            {requiredRole === "parent" ? (
              <span className="inline-block text-[11px] font-bold px-2 py-0.5 rounded-full bg-[#FEF9C3] text-[#854D0E] border border-[#FACC15] mt-1">
                Phụ huynh
              </span>
            ) : (
              <div className="text-xs font-medium text-[#4B6356] mt-0.5">
                {requiredRole === "student" ? "Toán Lớp 5" : "Quản trị"}
              </div>
            )}
          </div>
        </Link>

        <nav className="flex-1 space-y-1">
          {navItems.map((item) => {
            const Icon = item.icon;
            const active = activeRoute === item.href || activeRoute.startsWith(item.href + "/");
            return (
              <Link
                key={item.href}
                href={item.href}
                prefetch
                onClick={() => {
                  if (pathname !== item.href) setPendingHref(item.href);
                }}
                className={clsx(
                  "flex items-center gap-3 px-4 py-3 rounded-2xl text-sm transition-colors duration-150",
                  active
                    ? "bg-[#EBF9EF] text-[#15803D] font-semibold border border-[#BCE5C9]"
                    : "text-[#4B6356] font-medium hover:text-[#14261C] hover:bg-[#F4FAF6] border border-transparent"
                )}
              >
                <Icon className="w-5 h-5 shrink-0" />
                <span>{item.label}</span>
              </Link>
            );
          })}
        </nav>

        <div className="pt-4 border-t border-[#EBF3ED] space-y-2">
          <div className="px-3.5 py-2.5 rounded-2xl bg-[#F7FBF8] border border-[#E6F1E9]">
            <div className="font-semibold text-sm text-[#14261C] truncate">{user.full_name}</div>
            <div className="text-xs text-[#4B6356] truncate">{user.username || user.email}</div>
          </div>
          <button
            type="button"
            onClick={handleLogout}
            className="w-full flex items-center gap-2.5 px-4 py-2.5 rounded-2xl text-sm font-medium text-[#4B6356] hover:bg-[#F4FAF6] hover:text-[#14261C] transition-colors"
          >
            <LogOut className="w-4 h-4" />
            Đăng xuất
          </button>
        </div>
      </aside>

      {/* Mobile / Tablet Top Header */}
      <header className="lg:hidden sticky top-0 z-30 bg-white/95 backdrop-blur border-b border-[#DCECE1] px-4 h-14 flex items-center justify-between">
        <Link href={defaultRouteForRole(user.role)} prefetch className="flex items-center gap-2">
          <MascotPanda size={34} mood="happy" />
          <span className="font-bold text-lg text-[#14261C]">QMath</span>
        </Link>

        {requiredRole === "student" && prof ? (
          <div className="flex items-center gap-2.5 text-sm font-semibold">
            <span className="flex items-center gap-1 text-[#15803D] bg-[#EBF9EF] px-2.5 py-1 rounded-xl border border-[#C6E8CE]">
              <Flame className="w-4 h-4 text-[#15803D] fill-[#16A34A]" />
              {prof.current_streak}
            </span>
            <span className="flex items-center gap-1 text-[#15803D] bg-[#EBF9EF] px-2.5 py-1 rounded-xl border border-[#BCE5C9]">
              <Star className="w-4 h-4 fill-[#16A34A] text-[#166534]" />
              {prof.star_balance}
            </span>
          </div>
        ) : (
          <button type="button" onClick={handleLogout} className="text-xs font-medium text-[#4B6356] flex items-center gap-1">
            <LogOut className="w-4 h-4" /> Thoát
          </button>
        )}
      </header>

      {/* Main Content */}
      <div className="flex-1 lg:pl-60 pb-20 lg:pb-10">
        <div
          className={clsx(
            "mx-auto px-4 sm:px-6 py-7",
            rightPanel
              ? "max-w-6xl grid grid-cols-1 lg:grid-cols-[minmax(0,1fr)_296px] gap-6 items-start"
              : "max-w-5xl"
          )}
        >
          <main className="min-w-0">{children}</main>
          {rightPanel && (
            <aside className="hidden lg:block lg:sticky lg:top-6 max-h-[calc(100vh-3rem)] overflow-y-auto no-scrollbar space-y-4">
              {rightPanel}
            </aside>
          )}
        </div>
      </div>

      {/* Mobile Bottom Navigation */}
      {requiredRole === "student" && (
        <nav className="lg:hidden fixed bottom-0 inset-x-0 z-40 bg-white/95 backdrop-blur border-t border-[#DCECE1] px-2 py-1.5 flex items-center justify-around">
          {STUDENT_NAV.slice(0, 5).map((item) => {
            const Icon = item.icon;
            const active = activeRoute === item.href || activeRoute.startsWith(item.href + "/");
            return (
              <Link
                key={item.href}
                href={item.href}
                prefetch
                onClick={() => {
                  if (pathname !== item.href) setPendingHref(item.href);
                }}
                className={clsx(
                  "flex flex-col items-center gap-0.5 px-2.5 py-1 rounded-xl text-[11px] font-semibold transition-colors",
                  active ? "text-[#15803D] bg-[#EBF9EF]" : "text-[#4B6356]"
                )}
              >
                <Icon className="w-5 h-5" />
                <span>{item.label}</span>
              </Link>
            );
          })}
        </nav>
      )}
    </div>
  );
}
