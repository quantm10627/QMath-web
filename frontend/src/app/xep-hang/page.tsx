"use client";

import React, { useEffect, useState } from "react";
import { Flame, Trophy } from "lucide-react";
import { AppShell } from "@/components/layout/AppShell";
import { MascotPanda } from "@/components/ui/MascotPanda";
import { apiFetch, getCachedApi } from "@/lib/api";

export default function LeaderboardPage() {
  const [data, setData] = useState<any>(() => getCachedApi("/rewards/leaderboard/weekly"));

  useEffect(() => {
    apiFetch("/rewards/leaderboard/weekly").then(setData).catch(() => {});
  }, []);

  return (
    <AppShell requiredRole="student">
      <div className="max-w-3xl mx-auto space-y-6">
        <div className="q-card p-6 flex items-center justify-between gap-4">
          <div>
            <h1 className="font-bold text-3xl text-black flex items-center gap-2.5">
              <Trophy className="w-8 h-8 text-[#16A34A]" /> Bảng xếp hạng tuần
            </h1>
            <p className="text-sm font-medium text-[#4B6356] mt-1.5">
              Học đều mỗi ngày để cùng nhau tiến bộ nhé! {data?.my_rank ? `Hạng hiện tại của con: #${data.my_rank}` : ""}
            </p>
          </div>
          <MascotPanda size={76} mood="celebrate" hatKey="hat_crown" />
        </div>

        <div className="q-card divide-y divide-slate-100 overflow-hidden">
          {(data?.entries || []).map((row: any) => (
            <div
              key={row.student_id}
              className={`px-5 py-4 flex items-center justify-between gap-4 ${
                row.is_me ? "bg-emerald-50/90" : "bg-white"
              }`}
            >
              <div className="flex items-center gap-4">
                <div
                  className={`w-10 h-10 rounded-2xl flex items-center justify-center font-display font-black text-lg ${
                    row.rank === 1
                      ? "bg-[#16A34A] text-white"
                      : row.rank === 2
                      ? "bg-[#DCFCE7] text-[#15803D]"
                      : row.rank === 3
                      ? "bg-[#EBF9EF] text-[#15803D]"
                      : "bg-[#F4FAF6] text-[#4B6356]"
                  }`}
                >
                  {row.rank}
                </div>
                <MascotPanda size={46} mood="happy" frameKey={row.frame_key} />
                <div>
                  <div className="font-display font-black text-base text-slate-900">
                    {row.display_name} {row.is_me && <span className="text-xs text-emerald-700">(Bạn)</span>}
                  </div>
                  <div className="text-xs font-semibold text-slate-500 flex items-center gap-2">
                    <span>Cấp {row.level}</span>
                    <span className="flex items-center gap-0.5 text-[#15803D]">
                      <Flame className="w-3.5 h-3.5 text-[#15803D] fill-[#16A34A]" /> {row.current_streak} ngày
                    </span>
                  </div>
                </div>
              </div>
              <div className="font-display font-black text-lg text-emerald-700">{row.weekly_xp} XP</div>
            </div>
          ))}
        </div>
      </div>
    </AppShell>
  );
}
