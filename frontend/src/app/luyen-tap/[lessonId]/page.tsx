"use client";

import React, { useEffect, useRef, useState } from "react";
import Link from "next/link";
import { useParams, useSearchParams } from "next/navigation";
import { AnimatePresence, motion } from "framer-motion";
import {
  ArrowRight,
  Award,
  CheckCircle2,
  Flame,
  MessageCircleHeart,
  RotateCcw,
  Sparkles,
  Star,
  Volume2,
  VolumeX,
  X,
} from "lucide-react";
import { MascotPanda } from "@/components/ui/MascotPanda";
import { MathText } from "@/components/ui/MathText";
import { QButton } from "@/components/ui/QButton";
import {
  isQuestionAnswerReady,
  QuestionWidget,
  StudentQuestion,
} from "@/components/learning/QuestionWidget";
import { TutorDrawer } from "@/components/learning/TutorDrawer";
import { apiFetch } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";
import {
  isSoundEnabled,
  playCelebrationSound,
  playCorrectSound,
  playWrongSound,
  setSoundEnabled,
} from "@/lib/sound";

export default function PracticeSessionPage() {
  const params = useParams();
  const searchParams = useSearchParams();
  const lessonId = Number(params?.lessonId);
  const tier = (searchParams.get("tier") || "basic") as "basic" | "supplementary" | "advanced";
  const { refreshUser } = useAuth();

  const [sessionId, setSessionId] = useState<string | null>(null);
  const [lessonMeta, setLessonMeta] = useState<any>(null);
  const [question, setQuestion] = useState<StudentQuestion | null>(null);
  const [answerValue, setAnswerValue] = useState<Record<string, any> | null>(null);
  const [progress, setProgress] = useState({ current: 0, total: 6, initialTotal: 6, combo: 0 });
  const [feedback, setFeedback] = useState<any>(null);
  const [completion, setCompletion] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [checking, setChecking] = useState(false);
  const [tutorOpen, setTutorOpen] = useState(false);
  const [lastWrongStr, setLastWrongStr] = useState<string>("");
  const [soundOn, setSoundOn] = useState<boolean>(true);
  const questionStartRef = useRef<number>(Date.now());

  useEffect(() => {
    setSoundOn(isSoundEnabled());
  }, []);

  const toggleSound = () => {
    const next = !soundOn;
    setSoundOn(next);
    setSoundEnabled(next);
  };

  useEffect(() => {
    if (!lessonId) return;
    setLoading(true);
    apiFetch("/practice/sessions/start", {
      method: "POST",
      body: JSON.stringify({ lesson_id: lessonId, difficulty_tier: tier }),
    })
      .then((res) => {
        setSessionId(res.session_id);
        setLessonMeta(res.lesson);
        setQuestion(res.current_question);
        setProgress({
          current: 0,
          total: res.queue_length,
          initialTotal: res.initial_total,
          combo: 0,
        });
        questionStartRef.current = Date.now();
      })
      .finally(() => setLoading(false));
  }, [lessonId, tier]);

  const handleCheck = async () => {
    if (!sessionId || !question || !answerValue || checking) return;
    setChecking(true);
    try {
      const elapsed = Date.now() - questionStartRef.current;
      const res = await apiFetch(`/practice/sessions/${sessionId}/answer`, {
        method: "POST",
        body: JSON.stringify({
          question_id: question.id,
          submitted_answer_json: answerValue,
          time_spent_ms: elapsed,
        }),
      });
      setFeedback(res);
      if (res.is_correct) {
        playCorrectSound();
      } else {
        playWrongSound();
      }
      setProgress({
        current: res.current_index,
        total: res.queue_length,
        initialTotal: res.initial_total,
        combo: res.current_combo,
      });
      if (!res.is_correct) {
        const raw =
          answerValue.value ??
          answerValue.selected_id ??
          answerValue.sign ??
          (answerValue.blanks ? JSON.stringify(answerValue.blanks) : null) ??
          (answerValue.cells ? JSON.stringify(answerValue.cells) : null) ??
          (answerValue.slots ? answerValue.slots.join(" ") : "");
        setLastWrongStr(String(raw || ""));
      } else {
        setLastWrongStr("");
      }
    } finally {
      setChecking(false);
    }
  };

  const handleContinue = async () => {
    if (!feedback || !sessionId) return;
    if (feedback.ready_to_complete) {
      const done = await apiFetch(`/practice/sessions/${sessionId}/complete`, { method: "POST" });
      setCompletion(done);
      playCelebrationSound();
      refreshUser();
    } else {
      setQuestion(feedback.next_question);
      setAnswerValue(null);
      setFeedback(null);
      setLastWrongStr("");
      questionStartRef.current = Date.now();
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen flex flex-col items-center justify-center gap-3 bg-[#F7FAF7]">
        <MascotPanda size={92} mood="happy" animate />
        <p className="font-medium text-sm text-[#52635A]">Đang chuẩn bị bài tập cùng Gấu Trúc Pipo...</p>
      </div>
    );
  }

  if (completion) {
    return (
      <div className="min-h-screen bg-[#F7FAF7] flex items-center justify-center p-4">
        <motion.div
          initial={{ opacity: 0, scale: 0.96, y: 12 }}
          animate={{ opacity: 1, scale: 1, y: 0 }}
          transition={{ type: "spring", stiffness: 360, damping: 30 }}
          className="q-card max-w-lg w-full p-8 text-center space-y-6"
        >
          <div className="flex justify-center">
            <MascotPanda size={132} mood="celebrate" frameKey="frame_rainbow" animate />
          </div>
          <div>
            <h1 className="text-3xl font-bold text-[#15803D]">Hoàn thành xuất sắc!</h1>
            <p className="text-[#52635A] mt-1">{lessonMeta?.title}</p>
          </div>

          <div className="grid grid-cols-3 gap-3">
            <div className="p-3.5 rounded-2xl bg-[#EBF7EE] border border-[#C6E8CE]">
              <div className="text-xs font-medium text-[#15803D]">Kinh nghiệm</div>
              <div className="font-bold text-2xl text-[#166534] mt-0.5">+{completion.xp_awarded} XP</div>
            </div>
            <div className="p-3.5 rounded-2xl bg-[#EBF9EF] border border-[#BCE5C9]">
              <div className="text-xs font-medium text-[#15803D]">Sao Vàng</div>
              <div className="font-bold text-2xl text-[#15803D] flex items-center justify-center gap-1 mt-0.5">
                <Star className="w-5 h-5 fill-[#16A34A]" /> +{completion.stars_awarded}
              </div>
            </div>
            <div className="p-3.5 rounded-2xl bg-[#F7FBF8] border border-[#DCECE1]">
              <div className="text-xs font-medium text-[#4B6356]">Chính xác</div>
              <div className="font-bold text-2xl text-[#14261C] mt-0.5">{completion.accuracy_pct}%</div>
            </div>
          </div>

          {completion.parent_assignment_bonus_stars > 0 && (
            <div className="p-3.5 rounded-2xl bg-[#DCFCE7]/80 border border-[#86EFAC] text-[#14532D] font-semibold text-sm">
              Hoàn thành bài Ba/Mẹ giao! Con được cộng thêm +{completion.parent_assignment_bonus_stars} Sao Vàng.
            </div>
          )}

          {(completion.new_badges || []).length > 0 && (
            <div className="space-y-2 text-left">
              <div className="text-xs font-semibold text-[#15803D] flex items-center gap-1.5">
                <Award className="w-4 h-4" /> Huy hiệu mới đạt được
              </div>
              {completion.new_badges.map((b: any) => (
                <div key={b.code} className="p-3 rounded-2xl bg-[#EBF9EF] border border-[#BCE5C9] flex justify-between items-center">
                  <div>
                    <div className="font-bold text-sm text-[#14261C]">{b.name}</div>
                    <div className="text-xs text-[#4B6356]">{b.description}</div>
                  </div>
                  <span className="text-xs font-bold text-[#15803D]">+{b.reward_stars} Sao</span>
                </div>
              ))}
            </div>
          )}

          <div className="flex flex-col sm:flex-row gap-3 pt-2">
            <Link href="/hoc" className="flex-1">
              <QButton fullWidth variant="emerald" size="lg">
                Về Lộ trình học
              </QButton>
            </Link>
            <Link href="/cua-hang" className="flex-1">
              <QButton fullWidth variant="gold" size="lg">
                Xem Cửa hàng quà
              </QButton>
            </Link>
          </div>
        </motion.div>
      </div>
    );
  }

  const pct = Math.min(100, Math.round((progress.current / Math.max(1, progress.total)) * 100));
  const isRetryRound = progress.current >= progress.initialTotal;

  return (
    <div className="min-h-screen flex flex-col bg-[#F7FAF7]">
      {/* Clean Top Progress Bar */}
      <header className="sticky top-0 z-30 bg-white/95 backdrop-blur border-b border-[#E2ECE4] px-4 py-3.5">
        <div className="max-w-3xl mx-auto flex items-center gap-4">
          <Link href="/hoc" className="p-2 rounded-xl hover:bg-[#F2F7F3] text-[#52635A]" aria-label="Quay lại lộ trình">
            <X className="w-5 h-5" />
          </Link>

          <div className="flex-1 h-3 rounded-full bg-[#E2ECE4] overflow-hidden">
            <motion.div
              animate={{ width: `${Math.max(8, pct)}%` }}
              transition={{ type: "spring", stiffness: 260, damping: 28 }}
              className="h-full bg-[#16A34A] rounded-full"
            />
          </div>

          <div className="flex items-center gap-2.5 shrink-0">
            {progress.combo >= 2 && (
              <span className="px-2.5 py-1 rounded-full bg-[#EBF9EF] text-[#15803D] font-semibold text-xs flex items-center gap-1 border border-[#BCE5C9]">
                <Flame className="w-3.5 h-3.5 text-[#166534] fill-[#16A34A]" /> {progress.combo} câu đúng liên tiếp
              </span>
            )}
            <span className="text-sm font-semibold text-[#52635A]">
              {Math.min(progress.current + 1, progress.total)}/{progress.total}
            </span>
            <button
              type="button"
              onClick={toggleSound}
              aria-label={soundOn ? "Tắt âm thanh" : "Bật âm thanh"}
              title={soundOn ? "Đang bật âm thanh" : "Đang tắt âm thanh"}
              className={`p-2 rounded-xl border transition-colors ${
                soundOn
                  ? "bg-[#EBF9EF] border-[#BCE5C9] text-[#15803D]"
                  : "bg-white border-[#DCECE1] text-[#8AA394]"
              }`}
            >
              {soundOn ? <Volume2 className="w-4 h-4" /> : <VolumeX className="w-4 h-4" />}
            </button>
          </div>
        </div>
      </header>

      {/* Smooth Animated Question Container */}
      <main className="flex-1 max-w-3xl w-full mx-auto px-4 py-7 pb-44">
        {isRetryRound && (
          <div className="mb-4 px-4 py-2.5 rounded-2xl bg-[#EBF9EF] border border-[#BCE5C9] text-[#15803D] text-sm font-semibold flex items-center gap-2">
            <RotateCcw className="w-4 h-4" /> Ôn lại câu chưa đúng lúc nãy — con làm lại thật cẩn thận nhé!
          </div>
        )}

        <AnimatePresence mode="wait">
          {question && (
            <motion.div
              key={`${question.id}-${progress.current}`}
              initial={{ opacity: 0, x: 18 }}
              animate={{ opacity: 1, x: 0 }}
              exit={{ opacity: 0, x: -18 }}
              transition={{ duration: 0.22, ease: "easeOut" }}
              className="q-card p-6 sm:p-8"
            >
              <div className="text-xs font-medium text-[#52635A] mb-3">
                {lessonMeta?.topic_title} • {lessonMeta?.title}
              </div>
              <QuestionWidget
                question={question}
                value={answerValue}
                onChange={setAnswerValue}
                disabled={Boolean(feedback)}
              />
            </motion.div>
          )}
        </AnimatePresence>
      </main>

      {/* Bottom Action & Encouraging Feedback Bar */}
      <footer
        className={`fixed bottom-0 inset-x-0 z-30 border-t px-4 py-4 transition-colors duration-300 ${
          feedback
            ? feedback.is_correct
              ? "bg-[#EBF7EE] border-[#B6E2C0]"
              : "bg-[#EBF9EF] border-[#BCE5C9]"
            : "bg-white border-[#E2ECE4]"
        }`}
      >
        <div className="max-w-3xl mx-auto space-y-3.5">
          <AnimatePresence>
            {feedback && (
              <motion.div
                initial={{ opacity: 0, y: 12 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0, y: 8 }}
                transition={{ type: "spring", stiffness: 400, damping: 32 }}
                className="flex items-start gap-3.5"
              >
                <MascotPanda
                  size={56}
                  mood={feedback.is_correct ? "celebrate" : "encourage"}
                  className="shrink-0"
                />
                <div className="space-y-1.5 flex-1">
                  <div
                    className={`font-bold text-base flex items-center gap-1.5 ${
                      feedback.is_correct ? "text-[#15803D]" : "text-[#14532D]"
                    }`}
                  >
                    {feedback.is_correct ? (
                      <CheckCircle2 className="w-5 h-5" />
                    ) : (
                      <Sparkles className="w-5 h-5" />
                    )}
                    {feedback.is_correct ? "Chính xác!" : "Cố lên, con làm lại câu này ở cuối bài nhé!"}
                  </div>
                  <p className="text-sm text-[#35453C]">
                    <MathText text={feedback.feedback_message} />
                  </p>
                  {feedback.is_correct && (feedback.solution_steps || []).length > 0 && (
                    <div className="mt-2 p-3.5 rounded-2xl bg-white/90 border border-[#C6E8CE] text-sm space-y-1">
                      {feedback.solution_steps.map((s: any) => (
                        <div key={s.step}>
                          <strong>Bước {s.step} ({s.title}):</strong> <MathText text={s.content_md} />
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              </motion.div>
            )}
          </AnimatePresence>

          <div className="flex items-center justify-between gap-3">
            {question && (
              <QButton variant="sky" size="md" onClick={() => setTutorOpen(true)}>
                <MessageCircleHeart className="w-4 h-4" /> Hỏi Gia sư Pipo
              </QButton>
            )}

            {!feedback ? (
              <QButton
                variant="emerald"
                size="lg"
                disabled={!isQuestionAnswerReady(question, answerValue) || checking}
                onClick={handleCheck}
                className="min-w-[170px]"
              >
                {checking ? "Đang kiểm tra..." : "Kiểm tra"}
              </QButton>
            ) : (
              <QButton
                variant={feedback.is_correct ? "emerald" : "amber"}
                size="lg"
                onClick={handleContinue}
                className="min-w-[170px]"
              >
                {feedback.ready_to_complete ? "Hoàn thành bài" : "Câu tiếp theo"}{" "}
                <ArrowRight className="w-4 h-4" />
              </QButton>
            )}
          </div>
        </div>
      </footer>

      {question && (
        <TutorDrawer
          open={tutorOpen}
          onClose={() => setTutorOpen(false)}
          questionId={question.id}
          contextType="practice"
          studentWrongAnswer={lastWrongStr}
        />
      )}
    </div>
  );
}
