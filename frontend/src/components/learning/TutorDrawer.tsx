"use client";

import React, { useEffect, useRef, useState } from "react";
import { AnimatePresence, motion } from "framer-motion";
import { Send, Sparkles, X } from "lucide-react";
import { MascotPanda } from "@/components/ui/MascotPanda";
import { MathText } from "@/components/ui/MathText";
import { streamTutorChat } from "@/lib/api";

interface TutorMessage {
  id: string;
  sender: "student" | "tutor";
  content: string;
  tier?: number;
}

interface TutorDrawerProps {
  open: boolean;
  onClose: () => void;
  questionId: string;
  contextType?: "practice" | "exam_review";
  examSessionId?: string;
  studentWrongAnswer?: string;
}

export function TutorDrawer({
  open,
  onClose,
  questionId,
  contextType = "practice",
  examSessionId,
  studentWrongAnswer,
}: TutorDrawerProps) {
  const [messages, setMessages] = useState<TutorMessage[]>([]);
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [currentTier, setCurrentTier] = useState<number>(0);
  const [remainingToday, setRemainingToday] = useState<number | null>(null);
  const [input, setInput] = useState("");
  const [streaming, setStreaming] = useState(false);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    setMessages([]);
    setSessionId(null);
    setCurrentTier(0);
    setErrorMsg(null);
  }, [questionId]);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, streaming]);

  useEffect(() => {
    if (open && messages.length === 0 && !streaming && questionId) {
      askTutor("Pipo gợi ý bước đầu tiên giúp con nhé!", 1);
    }
  }, [open, questionId]);

  const askTutor = async (text: string, requestedTier?: number) => {
    if (!text.trim() || streaming) return;
    setErrorMsg(null);
    setStreaming(true);

    const userMsgId = `u_${Date.now()}`;
    const tutorMsgId = `t_${Date.now() + 1}`;
    setMessages((prev) => [
      ...prev,
      { id: userMsgId, sender: "student", content: text },
      { id: tutorMsgId, sender: "tutor", content: "" },
    ]);
    setInput("");

    await streamTutorChat(
      {
        question_id: questionId,
        context_type: contextType,
        exam_session_id: examSessionId,
        session_id: sessionId,
        student_wrong_answer: studentWrongAnswer || undefined,
        message: text,
        requested_tier: requestedTier,
      },
      {
        onMeta: (meta) => {
          if (meta.session_id) setSessionId(meta.session_id);
          if (meta.socratic_tier) setCurrentTier(meta.socratic_tier);
          if (typeof meta.remaining_today === "number") setRemainingToday(meta.remaining_today);
          setMessages((prev) =>
            prev.map((m) => (m.id === tutorMsgId ? { ...m, tier: meta.socratic_tier } : m))
          );
        },
        onToken: (chunk) => {
          setMessages((prev) =>
            prev.map((m) => (m.id === tutorMsgId ? { ...m, content: m.content + chunk } : m))
          );
        },
        onDone: () => {
          setStreaming(false);
        },
        onError: (err) => {
          setErrorMsg(err.message);
          setMessages((prev) => prev.filter((m) => m.id !== tutorMsgId));
          setStreaming(false);
        },
      }
    );
    setStreaming(false);
  };

  return (
    <AnimatePresence>
      {open && (
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          exit={{ opacity: 0 }}
          transition={{ duration: 0.2 }}
          className="fixed inset-0 z-50 flex justify-end bg-slate-900/30 backdrop-blur-[2px]"
          onClick={onClose}
        >
          <motion.div
            initial={{ x: "100%" }}
            animate={{ x: 0 }}
            exit={{ x: "100%" }}
            transition={{ type: "spring", stiffness: 360, damping: 34 }}
            onClick={(e) => e.stopPropagation()}
            className="w-full sm:w-[430px] bg-white h-full shadow-2xl flex flex-col border-l border-[#DCE7DE]"
          >
            {/* Header */}
            <div className="px-5 py-4 bg-[#18221D] text-white flex items-center justify-between">
              <div className="flex items-center gap-3">
                <div className="bg-white/10 p-1 rounded-2xl">
                  <MascotPanda size={40} mood="thinking" />
                </div>
                <div>
                  <h3 className="font-bold text-base leading-tight">Gia sư Gấu Trúc Pipo</h3>
                  <div className="text-xs text-emerald-200 mt-0.5">
                    Gợi ý bước {Math.max(1, currentTier)}/3
                    {remainingToday !== null ? ` • Còn ${remainingToday} lượt hôm nay` : ""}
                  </div>
                </div>
              </div>
              <button
                onClick={onClose}
                className="p-2 rounded-xl hover:bg-white/15 transition-colors"
                aria-label="Đóng Gia sư"
              >
                <X className="w-5 h-5" />
              </button>
            </div>

            {/* Messages */}
            <div className="flex-1 overflow-y-auto p-4 space-y-3.5 bg-[#F7FAF7]">
              {messages.map((m) => (
                <motion.div
                  key={m.id}
                  initial={{ opacity: 0, y: 8 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ duration: 0.2 }}
                  className={m.sender === "student" ? "flex justify-end" : "flex justify-start"}
                >
                  <div
                    className={
                      m.sender === "student"
                        ? "max-w-[85%] rounded-2xl rounded-br-sm bg-[#16A34A] text-white px-4 py-2.5 text-sm font-medium"
                        : "max-w-[92%] rounded-2xl rounded-bl-sm bg-white border border-[#DCE7DE] px-4 py-3 text-[15px] text-[#18221D] shadow-sm space-y-2"
                    }
                  >
                    {m.sender === "tutor" && m.tier && (
                      <div className="flex items-center gap-1.5 text-xs font-semibold text-[#15803D] border-b border-[#EDF3EE] pb-1.5">
                        <Sparkles className="w-3.5 h-3.5 text-[#166534]" /> Gợi ý bước {m.tier}/3
                      </div>
                    )}
                    <div className="leading-relaxed">
                      {m.content ? (
                        <MathText text={m.content} />
                      ) : (
                        <span className="text-[#52635A] italic">Pipo đang suy nghĩ...</span>
                      )}
                    </div>
                  </div>
                </motion.div>
              ))}

              {errorMsg && (
                <div className="p-3.5 rounded-2xl bg-[#EBF9EF] border border-[#86EFAC] text-[#14532D] text-sm font-medium">
                  {errorMsg}
                </div>
              )}
              <div ref={bottomRef} />
            </div>

            {/* Quick Hint Step Buttons */}
            <div className="px-4 pt-2.5 pb-1.5 bg-white border-t border-[#EDF3EE] flex flex-wrap gap-2">
              {currentTier < 2 && (
                <button
                  type="button"
                  disabled={streaming}
                  onClick={() => askTutor("Pipo chia nhỏ bước tính giúp con nhé!", 2)}
                  className="text-xs font-semibold px-3 py-1.5 rounded-full bg-[#EBF9EF] hover:bg-[#DCFCE7] text-[#15803D] border border-[#BCE5C9] transition-colors"
                >
                  Chia nhỏ bước tính (Bước 2)
                </button>
              )}
              {currentTier < 3 && (
                <button
                  type="button"
                  disabled={streaming}
                  onClick={() => askTutor("Pipo hướng dẫn cách giải chi tiết từng bước giúp con nhé!", 3)}
                  className="text-xs font-semibold px-3 py-1.5 rounded-full bg-emerald-50 hover:bg-emerald-100 text-emerald-800 border border-emerald-200 transition-colors"
                >
                  Xem khung lời giải (Bước 3)
                </button>
              )}
            </div>

            {/* Input */}
            <form
              onSubmit={(e) => {
                e.preventDefault();
                askTutor(input);
              }}
              className="p-3.5 bg-white flex items-center gap-2"
            >
              <input
                type="text"
                value={input}
                onChange={(e) => setInput(e.target.value)}
                disabled={streaming}
                placeholder="Nhập câu hỏi toán của con..."
                className="flex-1 px-4 py-2.5 rounded-2xl border border-[#DCE7DE] focus:border-[#16A34A] focus:outline-none text-sm"
              />
              <button
                type="submit"
                disabled={streaming || !input.trim()}
                className="p-2.5 rounded-2xl bg-[#16A34A] hover:bg-[#15803D] text-white disabled:opacity-40 transition-colors"
                aria-label="Gửi câu hỏi"
              >
                <Send className="w-5 h-5" />
              </button>
            </form>
          </motion.div>
        </motion.div>
      )}
    </AnimatePresence>
  );
}
