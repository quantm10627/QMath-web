"use client";

import React, { useEffect, useState } from "react";
import { Award, CheckCircle2, Gift, Sparkles, Star } from "lucide-react";
import { AppShell } from "@/components/layout/AppShell";
import { QButton } from "@/components/ui/QButton";
import { apiFetch, getCachedApi } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";
import { formatVnText } from "@/lib/vn-text";

export default function DailyQuestsAndBadgesPage() {
  const { refreshUser } = useAuth();
  const [summary, setSummary] = useState<any>(() => getCachedApi("/rewards/summary"));
  const [badges, setBadges] = useState<any[]>(() => getCachedApi("/rewards/badges") || []);
  const [toast, setToast] = useState<string | null>(null);

  const load = async () => {
    const [s, b] = await Promise.all([apiFetch("/rewards/summary"), apiFetch("/rewards/badges")]);
    setSummary(s);
    setBadges(b);
  };

  useEffect(() => {
    load().catch(() => {});
  }, []);

  const claimChest = async (id: string) => {
    const res = await apiFetch(`/rewards/quests/${id}/claim`, { method: "POST" });
    setToast(res.message);
    await Promise.all([load(), refreshUser()]);
  };

  return (
    <AppShell requiredRole="student">
      <div className="space-y-8">
        <div>
          <h1 className="text-3xl font-bold text-[#14261C] tracking-tight">
            Nhiệm vụ ngày & Rương kho báu
          </h1>
          <p className="text-[#4B6356] text-[15px] mt-1">
            Hoàn thành 3 nhiệm vụ ngắn mỗi ngày để mở Rương nhận Sao và sưu tầm Huy hiệu.
          </p>
        </div>

        {toast && (
          <div className="p-4 rounded-2xl bg-[#EBF9EF] border border-[#86EFAC] text-[#14532D] font-semibold text-sm">
            {toast}
          </div>
        )}

        {/* 3 Daily Quests — Clean Green & White; Yellow ONLY on ready-to-claim Chest CTA */}
        <section className="grid grid-cols-1 md:grid-cols-3 gap-4">
          {(summary?.daily_quests || []).map((q: any) => {
            const pct = Math.min(100, Math.round((q.current_value / Math.max(1, q.target_value)) * 100));
            return (
              <div key={q.id} className="q-card p-6 flex flex-col justify-between gap-4">
                <div className="space-y-2.5">
                  <div className="flex items-center justify-between">
                    <span className="px-3 py-1 rounded-full bg-[#EBF9EF] border border-[#BCE5C9] text-[#15803D] text-xs font-bold flex items-center gap-1">
                      <Star className="w-3.5 h-3.5 fill-[#16A34A] text-[#16A34A]" /> +{q.reward_stars} Sao • +{q.reward_xp} XP
                    </span>
                    <Sparkles className="w-5 h-5 text-[#16A34A]" />
                  </div>
                  <h2 className="font-bold text-lg text-[#14261C] leading-snug">{formatVnText(q.title)}</h2>
                  <div className="space-y-1.5 pt-1">
                    <div className="flex justify-between text-xs font-semibold text-[#4B6356]">
                      <span>Tiến độ</span>
                      <span className="text-[#15803D]">
                        {q.current_value} / {q.target_value}
                      </span>
                    </div>
                    <div className="h-2.5 rounded-full bg-[#E6F1E9] overflow-hidden">
                      <div
                        className="h-full bg-[#16A34A] rounded-full transition-all duration-300"
                        style={{ width: `${pct}%` }}
                      />
                    </div>
                  </div>
                </div>

                {q.chest_claimed ? (
                  <div className="py-2.5 px-4 rounded-2xl bg-[#EBF9EF] border border-[#BCE5C9] text-[#15803D] font-semibold text-sm flex items-center justify-center gap-1.5">
                    <CheckCircle2 className="w-4 h-4" /> Đã mở Rương
                  </div>
                ) : q.is_completed ? (
                  <QButton variant="highlight" fullWidth onClick={() => claimChest(q.id)}>
                    <Gift className="w-4 h-4" /> Mở Rương Kho Báu!
                  </QButton>
                ) : (
                  <div className="py-2.5 text-center text-xs font-semibold text-[#647D6E] bg-[#F7FBF8] border border-[#E6F1E9] rounded-2xl">
                    Đang thực hiện ({pct}%)
                  </div>
                )}
              </div>
            );
          })}
        </section>

        {/* Badges Gallery — Clean White & Green */}
        <section className="space-y-4">
          <h2 className="font-bold text-2xl text-[#14261C] flex items-center gap-2">
            <Award className="w-6 h-6 text-[#16A34A]" /> Bộ sưu tập Huy hiệu ({badges.filter((b) => b.earned).length}/{badges.length})
          </h2>
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
            {badges.map((b) => (
              <div
                key={b.id}
                className={`q-card p-5 flex items-start gap-4 transition-colors ${
                  b.earned ? "border-[#86EFAC] bg-[#F4FBF6]" : "opacity-75"
                }`}
              >
                <div
                  className={`w-12 h-12 rounded-2xl flex items-center justify-center shrink-0 ${
                    b.earned ? "bg-[#16A34A] text-white" : "bg-[#EDF3EE] text-[#647D6E]"
                  }`}
                >
                  <Award className="w-6 h-6" />
                </div>
                <div>
                  <div className="font-bold text-[15px] text-[#14261C]">{formatVnText(b.name)}</div>
                  <p className="text-xs text-[#4B6356] mt-0.5 leading-relaxed">{formatVnText(b.description)}</p>
                  <div className={`text-xs font-semibold mt-1.5 ${b.earned ? "text-[#15803D]" : "text-[#647D6E]"}`}>
                    {b.earned ? "✓ Đã sở hữu" : `Thưởng +${b.reward_stars}\u00A0Sao`}
                  </div>
                </div>
              </div>
            ))}
          </div>
        </section>
      </div>
    </AppShell>
  );
}
