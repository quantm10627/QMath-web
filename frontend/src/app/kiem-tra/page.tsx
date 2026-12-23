"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { Award, Clock, FileCheck2, Lock, Play, Star } from "lucide-react";
import { AppShell } from "@/components/layout/AppShell";
import { PublicHeader } from "@/components/layout/PublicHeader";
import { QButton } from "@/components/ui/QButton";
import { apiFetch, getCachedApi } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";
import { formatVnText, splitExamTitle } from "@/lib/vn-text";

const TIERS = [
  { id: "all", label: "Tất cả" },
  { id: "15m", label: "15 phút" },
  { id: "30m", label: "30 phút" },
  { id: "60m", label: "45–60 phút" },
];

function getExamTierStyle(tier: string, duration?: number) {
  if (tier === "60m" || (duration && duration >= 45)) {
    return {
      badgeCls: "bg-[#14261C] text-white border-black",
      label: duration ? `${duration} phút` : "45–60 phút",
    };
  }
  if (tier === "30m" || duration === 30) {
    return {
      badgeCls: "bg-[#166534] text-white border-[#14532D]",
      label: "30 phút",
    };
  }
  return {
    badgeCls: "bg-[#22C55E] text-white border-[#16A34A]",
    label: "15 phút",
  };
}

export default function ExamCenterPage() {
  const { user } = useAuth();
  const router = useRouter();
  const [tier, setTier] = useState("all");
  const [templates, setTemplates] = useState<any[]>(() => getCachedApi("/exams/templates") || []);
  const [history, setHistory] = useState<any[]>(() => getCachedApi("/exams/history") || []);
  const [startingId, setStartingId] = useState<number | null>(null);

  useEffect(() => {
    const query = tier === "all" ? "" : `?tier=${tier}`;
    apiFetch(`/exams/templates${query}`).then(setTemplates).catch(() => {});
    if (user?.role === "student") {
      apiFetch("/exams/history").then(setHistory).catch(() => {});
    }
  }, [tier, user?.role]);

  const startExam = async (templateId: number) => {
    if (!user) {
      router.push("/dang-nhap");
      return;
    }
    setStartingId(templateId);
    try {
      const res = await apiFetch("/exams/sessions/start", {
        method: "POST",
        body: JSON.stringify({ template_id: templateId }),
      });
      router.push(`/kiem-tra/phong-thi/${res.session_id}`);
    } finally {
      setStartingId(null);
    }
  };

  const content = (
    <div className="space-y-8">
      <div className="space-y-1.5">
        <h1 className="text-3xl font-bold text-[#14261C] tracking-tight">
          {formatVnText("Đề kiểm tra Toán Lớp 5")}
        </h1>
        <p className="text-[#4B6356] text-[15px] max-w-3xl">
          {formatVnText(
            "Luyện phản xạ và phân bổ thời gian với đề 15 phút, 30 phút và 45–60 phút. Sau khi nộp bài, Gia sư Pipo sẽ mở khóa để cùng chữa từng câu sai."
          )}
        </p>
      </div>

      {/* Filter Pills */}
      <div className="flex flex-wrap gap-2">
        {TIERS.map((t) => (
          <button
            key={t.id}
            type="button"
            onClick={() => setTier(t.id)}
            className={`px-4 py-2 rounded-2xl font-semibold text-sm border transition-colors ${
              tier === t.id
                ? "bg-[#16A34A] text-white border-[#15803D]"
                : "bg-white text-[#4B6356] border-[#DCECE1] hover:bg-[#F1F8F3]"
            }`}
          >
            {t.label}
          </button>
        ))}
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
        {templates.map((tpl) => {
          const style = getExamTierStyle(tpl.tier, tpl.duration_minutes);
          const titleParts = splitExamTitle(tpl.title);
          return (
            <article key={tpl.id} className="q-card p-6 flex flex-col justify-between gap-4">
              <div className="space-y-2.5">
                <div className="flex items-center justify-between gap-2">
                  <span className={`px-3 py-1 rounded-full text-xs font-semibold border ${style.badgeCls}`}>
                    {tpl.duration_minutes}&nbsp;phút • {tpl.total_questions}&nbsp;câu
                  </span>
                  <span className="text-xs font-semibold text-[#15803D] flex items-center gap-1">
                    <Star className="w-4 h-4 fill-[#16A34A]" /> +{tpl.star_reward}&nbsp;Sao
                  </span>
                </div>
                <div className="space-y-0.5">
                  {titleParts.prefix && (
                    <div className="text-xs font-semibold text-[#4B6356] tracking-wide">
                      {titleParts.prefix}
                    </div>
                  )}
                  <h2 className="font-bold text-lg text-[#14261C] leading-snug">
                    {titleParts.main}
                  </h2>
                </div>
                <p className="text-sm text-[#4B6356] leading-relaxed">
                  {formatVnText(tpl.description)}
                </p>
                {tpl.best_score !== null && tpl.best_score !== undefined && (
                  <div className="inline-flex items-center gap-1.5 text-xs font-semibold text-[#15803D] bg-[#EBF9EF] px-3 py-1 rounded-xl">
                    <Award className="w-4 h-4" /> Điểm cao nhất: {tpl.best_score}/10 ({tpl.attempts_count}&nbsp;lần&nbsp;làm)
                  </div>
                )}
              </div>

              <div className="flex items-center justify-between gap-3 pt-3 border-t border-[#EBF3ED]">
                <span className="text-xs text-[#4B6356] flex items-center gap-1.5">
                  <Lock className="w-3.5 h-3.5" /> Tự làm không gợi ý
                </span>
                <QButton
                  variant="emerald"
                  disabled={startingId === tpl.id}
                  onClick={() => startExam(tpl.id)}
                >
                  <Play className="w-4 h-4" />{" "}
                  {startingId === tpl.id ? "Đang tạo đề..." : user?.role === "student" ? "Làm bài" : "Đăng nhập để làm"}
                </QButton>
              </div>
            </article>
          );
        })}
      </div>

      {user?.role === "student" && history.length > 0 && (
        <section className="q-card p-6 space-y-4">
          <h2 className="font-bold text-lg text-[#14261C] flex items-center gap-2">
            <FileCheck2 className="w-5 h-5 text-[#16A34A]" /> Bài kiểm tra đã làm gần đây
          </h2>
          <div className="divide-y divide-[#EBF3ED]">
            {history.map((h) => {
              const style = getExamTierStyle(h.tier);
              return (
                <div key={h.session_id} className="py-3 flex flex-wrap items-center justify-between gap-3">
                  <div>
                    <div className="flex flex-wrap items-center gap-2">
                      <span className={`px-2.5 py-0.5 rounded-full text-[11px] font-semibold border ${style.badgeCls}`}>
                        {style.label}
                      </span>
                      <span className="font-semibold text-[#14261C] text-sm">
                        {formatVnText(h.template_title)}
                      </span>
                    </div>
                    <div className="text-xs text-[#4B6356] flex items-center gap-1.5 mt-1">
                      <Clock className="w-3.5 h-3.5" /> Đúng {h.correct_count}/{h.total_questions} câu
                    </div>
                  </div>
                  <div className="flex items-center gap-3">
                    {h.status === "in_progress" ? (
                      <Link href={`/kiem-tra/phong-thi/${h.session_id}`}>
                        <QButton size="sm" variant="highlight">Tiếp tục làm</QButton>
                      </Link>
                    ) : (
                      <>
                        <span className="font-bold text-lg text-[#15803D]">{h.score}/10</span>
                        <Link href={`/kiem-tra/ket-qua/${h.session_id}`}>
                          <QButton size="sm" variant="ghost">Xem bài chữa</QButton>
                        </Link>
                      </>
                    )}
                  </div>
                </div>
              );
            })}
          </div>
        </section>
      )}
    </div>
  );

  if (user?.role === "student") {
    return <AppShell requiredRole="student">{content}</AppShell>;
  }

  return (
    <div className="min-h-screen bg-[#F7FBF8]">
      <PublicHeader />
      <main className="max-w-5xl mx-auto px-4 py-10">{content}</main>
    </div>
  );
}
