"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { useParams } from "next/navigation";
import {
  ArrowLeft,
  CheckCircle2,
  Clock,
  MessageCircleHeart,
  Sparkles,
  Star,
  XCircle,
} from "lucide-react";
import { AppShell } from "@/components/layout/AppShell";
import { MascotPanda } from "@/components/ui/MascotPanda";
import { MathText } from "@/components/ui/MathText";
import { GeometryRenderer } from "@/components/ui/GeometryRenderer";
import { QButton } from "@/components/ui/QButton";
import { TutorDrawer } from "@/components/learning/TutorDrawer";
import { apiFetch } from "@/lib/api";

export default function ExamReportPage() {
  const params = useParams();
  const sessionId = String(params?.sessionId || "");
  const [report, setReport] = useState<any>(null);
  const [reviewQuestion, setReviewQuestion] = useState<{ id: string; wrongAnswer: string } | null>(null);

  useEffect(() => {
    if (sessionId) {
      apiFetch(`/exams/sessions/${sessionId}/report`).then(setReport).catch(() => {});
    }
  }, [sessionId]);

  const analytics = report?.analytics || {};

  return (
    <AppShell requiredRole="student">
      <div className="space-y-6">
        <Link href="/kiem-tra" className="inline-flex items-center gap-1.5 text-sm font-medium text-[#52635A] hover:text-[#16A34A]">
          <ArrowLeft className="w-4 h-4" /> Quay lại danh sách đề kiểm tra
        </Link>

        {!report ? (
          <div className="q-card p-10 text-center text-[#52635A]">Đang tải kết quả bài kiểm tra...</div>
        ) : (
          <>
            <section className="q-card p-6 sm:p-8 flex flex-col md:flex-row items-center justify-between gap-6">
              <div className="flex items-center gap-5">
                <MascotPanda size={100} mood={report.score >= 8 ? "celebrate" : "encourage"} />
                <div>
                  <div className="flex flex-wrap items-center gap-2">
                    <span
                      className={`px-2.5 py-0.5 rounded-full text-xs font-semibold ${
                        report.template?.tier === "60m" || (report.template?.duration_minutes || 0) >= 45
                          ? "bg-[#14261C] text-white"
                          : report.template?.tier === "30m"
                          ? "bg-[#166534] text-white"
                          : "bg-[#22C55E] text-white"
                      }`}
                    >
                      {report.template?.duration_minutes} phút
                    </span>
                    <span className="text-xs font-semibold text-[#15803D]">{report.template?.title}</span>
                  </div>
                  <h1 className="text-4xl font-bold text-[#18221D] mt-1">
                    {report.score} <span className="text-xl text-[#52635A] font-medium">/ 10 điểm</span>
                  </h1>
                  <p className="text-sm text-[#52635A] mt-1">
                    Đúng {report.correct_count}/{report.total_questions} câu ({analytics.accuracy_pct}%) • Trung bình{" "}
                    {analytics.avg_time_per_question_sec || 0} giây/câu
                  </p>
                </div>
              </div>

              <div className="flex items-center gap-3">
                <div className="px-4 py-2.5 rounded-2xl bg-[#EBF9EF] border border-[#BCE5C9] font-bold text-[#15803D] flex items-center gap-1.5">
                  <Star className="w-5 h-5 fill-[#16A34A]" /> +{analytics.stars_earned || 0} Sao
                </div>
                <div className="px-4 py-2.5 rounded-2xl bg-[#EBF7EE] border border-[#C6E8CE] font-bold text-[#15803D]">
                  +{analytics.xp_earned || 0} XP
                </div>
              </div>
            </section>

            <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
              <section className="q-card p-6 space-y-3.5">
                <h2 className="font-bold text-lg text-[#18221D]">Kết quả theo từng chương</h2>
                <div className="space-y-3">
                  {(analytics.topic_breakdown || []).map((t: any) => (
                    <div key={t.topic_id} className="space-y-1">
                      <div className="flex justify-between text-xs font-medium text-[#18221D]">
                        <span>{t.topic_title}</span>
                        <span>
                          {t.correct}/{t.total} ({t.accuracy_pct}%)
                        </span>
                      </div>
                      <div className="h-2.5 rounded-full bg-[#EDF3EE] overflow-hidden">
                        <div
                          className={`h-full rounded-full ${
                            t.accuracy_pct >= 70 ? "bg-[#16A34A]" : "bg-[#15803D]"
                          }`}
                          style={{ width: `${t.accuracy_pct}%` }}
                        />
                      </div>
                    </div>
                  ))}
                </div>
              </section>

              <section className="q-card p-6 space-y-3">
                <h2 className="font-bold text-lg text-[#18221D] flex items-center gap-2">
                  <Sparkles className="w-5 h-5 text-[#166534]" /> Gợi ý cải thiện
                </h2>
                <ul className="space-y-2.5 text-sm text-[#35453C]">
                  {(analytics.habit_insights || []).map((ins: string, idx: number) => (
                    <li key={idx} className="p-3.5 rounded-2xl bg-[#F7FAF7] border border-[#DCE7DE]">
                      {ins}
                    </li>
                  ))}
                </ul>
              </section>
            </div>

            <section className="space-y-4">
              <h2 className="font-bold text-2xl text-[#18221D]">Chữa bài chi tiết cùng Gia sư Pipo</h2>

              {(report.items || []).map((item: any) => (
                <article
                  key={item.question_id}
                  className={`q-card p-6 space-y-3 border-l-4 ${
                    item.is_correct ? "border-l-[#16A34A]" : "border-l-[#16A34A]"
                  }`}
                >
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <div className="flex items-center gap-2 font-bold text-base">
                      {item.is_correct ? (
                        <CheckCircle2 className="w-5 h-5 text-[#16A34A]" />
                      ) : (
                        <XCircle className="w-5 h-5 text-[#15803D]" />
                      )}
                      <span>Câu {item.order}</span>
                      <span className="text-xs font-normal text-[#52635A] flex items-center gap-1 ml-2">
                        <Clock className="w-3.5 h-3.5" /> {item.time_spent_sec}s
                      </span>
                    </div>

                    {!item.is_correct && (
                      <QButton
                        size="sm"
                        variant="sky"
                        onClick={() =>
                          setReviewQuestion({
                            id: item.question_id,
                            wrongAnswer: JSON.stringify(item.submitted_answer_json || ""),
                          })
                        }
                      >
                        <MessageCircleHeart className="w-4 h-4" /> Chữa câu này cùng Pipo
                      </QButton>
                    )}
                  </div>

                  <div className="qmath-prompt-math text-lg font-semibold text-[#18221D]">
                    <MathText text={item.prompt_md} />
                  </div>
                  <GeometryRenderer spec={item.svg_spec_json} />

                  <div className="p-4 rounded-2xl bg-[#F7FAF7] border border-[#E2ECE4] text-sm space-y-1.5">
                    <div className="font-semibold text-[#15803D]">Cách giải:</div>
                    {(item.solution_steps_json || []).map((s: any) => (
                      <div key={s.step}>
                        <strong>Bước {s.step} ({s.title}):</strong> <MathText text={s.content_md} />
                      </div>
                    ))}
                  </div>
                </article>
              ))}
            </section>
          </>
        )}
      </div>

      {reviewQuestion && (
        <TutorDrawer
          open={Boolean(reviewQuestion)}
          onClose={() => setReviewQuestion(null)}
          questionId={reviewQuestion.id}
          contextType="exam_review"
          examSessionId={sessionId}
          studentWrongAnswer={reviewQuestion.wrongAnswer}
        />
      )}
    </AppShell>
  );
}
