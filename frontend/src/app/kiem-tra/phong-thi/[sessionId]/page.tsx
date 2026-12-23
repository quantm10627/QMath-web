"use client";

import React, { useCallback, useEffect, useRef, useState } from "react";
import { useParams, useRouter } from "next/navigation";
import { AnimatePresence, motion } from "framer-motion";
import { Check, ChevronLeft, ChevronRight, Clock, Flag, Lock, Send } from "lucide-react";
import { clsx } from "clsx";
import { MascotPanda } from "@/components/ui/MascotPanda";
import { QButton } from "@/components/ui/QButton";
import { QuestionWidget } from "@/components/learning/QuestionWidget";
import { apiFetch } from "@/lib/api";

export default function TimedExamRoomPage() {
  const params = useParams();
  const router = useRouter();
  const sessionId = String(params?.sessionId || "");

  const [session, setSession] = useState<any>(null);
  const [currentIdx, setCurrentIdx] = useState(0);
  const [answersMap, setAnswersMap] = useState<Record<string, any>>({});
  const [flaggedMap, setFlaggedMap] = useState<Record<string, boolean>>({});
  const [remainingSec, setRemainingSec] = useState<number>(0);
  const [saveStatus, setSaveStatus] = useState<"saved" | "saving">("saved");
  const [submitting, setSubmitting] = useState(false);
  const questionEnterRef = useRef<number>(Date.now());
  const timePerQRef = useRef<Record<string, number>>({});

  useEffect(() => {
    if (!sessionId) return;
    apiFetch(`/exams/sessions/${sessionId}`).then((data) => {
      if (data.status !== "in_progress") {
        router.replace(`/kiem-tra/ket-qua/${sessionId}`);
        return;
      }
      setSession(data);
      setRemainingSec(data.remaining_seconds || 0);
      const aMap: Record<string, any> = {};
      const fMap: Record<string, boolean> = {};
      const tMap: Record<string, number> = {};
      (data.questions || []).forEach((item: any) => {
        const qid = item.question.id;
        if (item.submitted_answer_json) aMap[qid] = item.submitted_answer_json;
        fMap[qid] = Boolean(item.is_flagged);
        tMap[qid] = item.time_spent_sec || 0;
      });
      setAnswersMap(aMap);
      setFlaggedMap(fMap);
      timePerQRef.current = tMap;
      questionEnterRef.current = Date.now();
    });
  }, [sessionId, router]);

  const handleSubmitExam = useCallback(async () => {
    if (submitting || !sessionId) return;
    setSubmitting(true);
    try {
      await apiFetch(`/exams/sessions/${sessionId}/submit`, { method: "POST" });
      router.replace(`/kiem-tra/ket-qua/${sessionId}`);
    } catch {
      setSubmitting(false);
    }
  }, [sessionId, submitting, router]);

  useEffect(() => {
    if (!session || session.status !== "in_progress") return;
    const timer = setInterval(() => {
      setRemainingSec((prev) => {
        if (prev <= 1) {
          clearInterval(timer);
          handleSubmitExam();
          return 0;
        }
        return prev - 1;
      });
    }, 1000);
    return () => clearInterval(timer);
  }, [session, handleSubmitExam]);

  const persistAnswer = async (
    questionId: string,
    ansPayload?: Record<string, any>,
    flagVal?: boolean
  ) => {
    setSaveStatus("saving");
    const elapsed = Math.max(1, Math.round((Date.now() - questionEnterRef.current) / 1000));
    const accumulated = (timePerQRef.current[questionId] || 0) + elapsed;
    timePerQRef.current[questionId] = accumulated;
    questionEnterRef.current = Date.now();

    try {
      const res = await apiFetch(`/exams/sessions/${sessionId}/answers/${questionId}`, {
        method: "PUT",
        body: JSON.stringify({
          ...(ansPayload !== undefined ? { submitted_answer_json: ansPayload } : {}),
          ...(flagVal !== undefined ? { is_flagged: flagVal } : {}),
          time_spent_sec: accumulated,
        }),
      });
      if (typeof res.remaining_seconds === "number") {
        setRemainingSec(res.remaining_seconds);
      }
    } finally {
      setSaveStatus("saved");
    }
  };

  if (!session) {
    return (
      <div className="min-h-screen flex flex-col items-center justify-center gap-3 bg-[#F7FAF7]">
        <MascotPanda size={88} mood="focus" animate />
        <p className="font-medium text-sm text-[#52635A]">Đang mở đề kiểm tra...</p>
      </div>
    );
  }

  const questions = session.questions || [];
  const currentItem = questions[currentIdx];
  const q = currentItem?.question;
  const mins = Math.floor(remainingSec / 60);
  const secs = remainingSec % 60;
  const totalSec = (session.template?.duration_minutes || 15) * 60;
  const isLowTime = remainingSec < totalSec * 0.2;
  const answeredCount = Object.keys(answersMap).length;

  return (
    <div className="min-h-screen bg-[#F7FAF7] flex flex-col">
      <header className="sticky top-0 z-30 bg-white/95 backdrop-blur border-b border-[#E2ECE4] px-4 py-3">
        <div className="max-w-6xl mx-auto flex flex-wrap items-center justify-between gap-3">
          <div>
            <div className="flex flex-wrap items-center gap-2">
              <span
                className={clsx(
                  "px-2.5 py-0.5 rounded-full text-xs font-semibold",
                  session.template?.tier === "60m" || (session.template?.duration_minutes || 0) >= 45
                    ? "bg-[#14261C] text-white"
                    : session.template?.tier === "30m"
                    ? "bg-[#166534] text-white"
                    : "bg-[#22C55E] text-white"
                )}
              >
                {session.template?.duration_minutes} phút
              </span>
              <span className="font-bold text-base sm:text-lg text-[#18221D]">
                {session.template?.title}
              </span>
            </div>
            <div className="text-xs text-[#52635A] flex items-center gap-2 mt-0.5">
              <span>Đã làm {answeredCount}/{questions.length} câu</span>
              <span>•</span>
              <span className="text-[#16A34A] flex items-center gap-1 font-medium">
                <Check className="w-3.5 h-3.5" /> {saveStatus === "saving" ? "Đang lưu..." : "Đã lưu tự động"}
              </span>
            </div>
          </div>

          <div className="flex items-center gap-3">
            <div
              className={clsx(
                "px-4 py-2 rounded-2xl font-bold text-lg flex items-center gap-2 border",
                isLowTime
                  ? "bg-[#FEF9C3] text-[#854D0E] border-[#FACC15]"
                  : "bg-[#EBF9EF] text-[#15803D] border-[#BCE5C9]"
              )}
            >
              <Clock className="w-4 h-4" />
              <span>
                {String(mins).padStart(2, "0")}:{String(secs).padStart(2, "0")}
              </span>
            </div>

            <QButton variant="emerald" size="sm" disabled={submitting} onClick={handleSubmitExam}>
              <Send className="w-4 h-4" /> {submitting ? "Đang chấm..." : "Nộp bài"}
            </QButton>
          </div>
        </div>
      </header>

      <div className="max-w-6xl w-full mx-auto px-4 py-6 grid grid-cols-1 lg:grid-cols-[1fr_270px] gap-6">
        <main className="q-card p-6 sm:p-8 flex flex-col justify-between gap-6">
          <AnimatePresence mode="wait">
            {q && (
              <motion.div
                key={q.id}
                initial={{ opacity: 0, y: 8 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0, y: -8 }}
                transition={{ duration: 0.18 }}
                className="space-y-4"
              >
                <div className="flex items-center justify-between gap-3 pb-3.5 border-b border-[#EDF3EE]">
                  <span className="font-bold text-lg text-[#15803D]">
                    Câu {currentIdx + 1} / {questions.length}
                  </span>
                  <button
                    type="button"
                    onClick={() => {
                      const nextFlag = !flaggedMap[q.id];
                      setFlaggedMap((prev) => ({ ...prev, [q.id]: nextFlag }));
                      persistAnswer(q.id, undefined, nextFlag);
                    }}
                    className={clsx(
                      "px-3.5 py-1.5 rounded-xl font-medium text-xs flex items-center gap-1.5 border transition-colors",
                      flaggedMap[q.id]
                        ? "bg-[#FEF9C3] text-[#854D0E] border-[#FACC15]"
                        : "bg-white text-[#52635A] border-[#DCE7DE] hover:bg-[#F7FAF7]"
                    )}
                  >
                    <Flag className="w-3.5 h-3.5" />
                    {flaggedMap[q.id] ? "Đã đánh dấu xem lại" : "Xem lại sau"}
                  </button>
                </div>

                <QuestionWidget
                  question={q}
                  value={answersMap[q.id] || null}
                  onChange={(val) => {
                    setAnswersMap((prev) => ({ ...prev, [q.id]: val }));
                    persistAnswer(q.id, val, undefined);
                  }}
                />
              </motion.div>
            )}
          </AnimatePresence>

          <div className="flex items-center justify-between pt-4 border-t border-[#EDF3EE]">
            <QButton
              variant="ghost"
              disabled={currentIdx === 0}
              onClick={() => {
                setCurrentIdx((i) => Math.max(0, i - 1));
                questionEnterRef.current = Date.now();
              }}
            >
              <ChevronLeft className="w-4 h-4" /> Câu trước
            </QButton>
            <QButton
              variant="sky"
              disabled={currentIdx === questions.length - 1}
              onClick={() => {
                setCurrentIdx((i) => Math.min(questions.length - 1, i + 1));
                questionEnterRef.current = Date.now();
              }}
            >
              Câu tiếp theo <ChevronRight className="w-4 h-4" />
            </QButton>
          </div>
        </main>

        <aside className="space-y-4">
          <div className="q-card p-5 space-y-3">
            <h2 className="font-semibold text-sm text-[#18221D]">Danh sách câu hỏi</h2>
            <div className="grid grid-cols-5 gap-2">
              {questions.map((item: any, idx: number) => {
                const qid = item.question.id;
                const answered = Boolean(answersMap[qid]);
                const flagged = Boolean(flaggedMap[qid]);
                const active = idx === currentIdx;
                return (
                  <button
                    key={qid}
                    type="button"
                    onClick={() => {
                      setCurrentIdx(idx);
                      questionEnterRef.current = Date.now();
                    }}
                    className={clsx(
                      "h-10 rounded-xl font-semibold text-sm relative border transition-colors",
                      active
                        ? "border-[#15803D] ring-2 ring-[#86EFAC] bg-[#16A34A] text-white"
                        : answered
                        ? "bg-[#EBF9EF] border-[#86EFAC] text-[#15803D]"
                        : "bg-[#F7FAF7] border-[#DCE7DE] text-[#52635A] hover:bg-[#EDF3EE]"
                    )}
                  >
                    {idx + 1}
                    {flagged && (
                      <span className="absolute -top-1 -right-1 w-2.5 h-2.5 rounded-full bg-[#FACC15] border border-white" />
                    )}
                  </button>
                );
              })}
            </div>
            <div className="flex flex-wrap gap-3 text-xs text-[#52635A] pt-1">
              <span className="flex items-center gap-1.5">
                <span className="w-3 h-3 rounded bg-[#BBF7D0] inline-block" /> Đã trả lời
              </span>
              <span className="flex items-center gap-1.5">
                <span className="w-2.5 h-2.5 rounded-full bg-[#FACC15] inline-block" /> Xem lại sau
              </span>
            </div>
          </div>

          <div className="q-card p-5 bg-[#F7FAF7] text-center space-y-2">
            <div className="flex justify-center">
              <MascotPanda size={64} mood="focus" />
            </div>
            <div className="font-semibold text-sm text-[#18221D] flex items-center justify-center gap-1.5">
              <Lock className="w-4 h-4 text-[#52635A]" /> Gia sư Pipo đang nghỉ
            </div>
            <p className="text-xs text-[#52635A] leading-relaxed">
              Con tập trung tự làm bài nhé. Nộp bài xong Pipo sẽ chữa chi tiết từng câu cùng con.
            </p>
          </div>
        </aside>
      </div>
    </div>
  );
}
