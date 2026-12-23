"use client";

import React, { useEffect, useState } from "react";
import { motion } from "framer-motion";
import { ArrowDown, ArrowUp, CheckCircle2, Delete } from "lucide-react";
import { clsx } from "clsx";
import { MathText } from "@/components/ui/MathText";
import { GeometryRenderer } from "@/components/ui/GeometryRenderer";

export interface StudentQuestion {
  id: string;
  question_type: "mcq" | "fill_blank" | "matching" | "ordering" | "true_false";
  difficulty_tier: string;
  prompt_md: string;
  content_json: Record<string, any>;
  svg_spec_json?: { kind: string; params: Record<string, any> } | null;
}

interface QuestionWidgetProps {
  question: StudentQuestion;
  value: Record<string, any> | null;
  onChange: (val: Record<string, any>) => void;
  disabled?: boolean;
}

const PAIR_COLORS = [
  "bg-[#EBF9EF] border-[#16A34A] text-[#14261C]",
  "bg-[#EBF9EF] border-[#15803D] text-[#14532D]",
  "bg-[#DCFCE7] border-[#15803D] text-[#14532D]",
  "bg-[#DCFCE7] border-[#166534] text-[#14532D]",
];

export function QuestionWidget({ question, value, onChange, disabled = false }: QuestionWidgetProps) {
  const [selectedLeft, setSelectedLeft] = useState<string | null>(null);

  useEffect(() => {
    setSelectedLeft(null);
    if (question.question_type === "ordering" && !value?.ordered_ids) {
      const items = question.content_json?.items || [];
      if (items.length > 0) {
        onChange({ ordered_ids: items.map((i: any) => i.id) });
      }
    }
  }, [question.id]);

  // Keyboard shortcuts 1..4 for MCQ
  useEffect(() => {
    if (disabled || question.question_type !== "mcq") return;
    const handler = (e: KeyboardEvent) => {
      if (["INPUT", "TEXTAREA"].includes((e.target as HTMLElement)?.tagName)) return;
      const idx = ["1", "2", "3", "4"].indexOf(e.key);
      const opts = question.content_json?.options || [];
      if (idx >= 0 && opts[idx]) {
        onChange({ selected_id: opts[idx].id });
      }
    };
    window.addEventListener("keydown", handler);
    return () => window.removeEventListener("keydown", handler);
  }, [disabled, question, onChange]);

  const tierLabel =
    question.difficulty_tier === "advanced"
      ? { text: "Nâng cao", cls: "bg-[#EBF9EF] text-[#15803D] border-[#BCE5C9]" }
      : question.difficulty_tier === "supplementary"
      ? { text: "Thực hành", cls: "bg-[#EBF9EF] text-[#15803D] border-[#BCE5C9]" }
      : { text: "Cơ bản", cls: "bg-[#EBF9EF] text-[#15803D] border-[#BCE5C9]" };

  return (
    <div className="space-y-6">
      <div className="flex items-center gap-2">
        <span className={clsx("text-xs font-semibold px-3 py-1 rounded-full border", tierLabel.cls)}>
          {tierLabel.text}
        </span>
      </div>

      {/* Prompt with +25% clearer numbers */}
      <div className="qmath-prompt-math text-[20px] sm:text-[23px] font-semibold text-[#18221D] leading-relaxed">
        <MathText text={question.prompt_md} />
      </div>

      {/* Dynamic SVG Geometry */}
      <GeometryRenderer spec={question.svg_spec_json} />

      {/* 1. MCQ — enlarged, clean numeric typography */}
      {question.question_type === "mcq" && (
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-3.5 pt-1">
          {(question.content_json?.options || []).map((opt: any, idx: number) => {
            const active = value?.selected_id === opt.id;
            return (
              <motion.button
                key={opt.id}
                type="button"
                whileTap={disabled ? undefined : { scale: 0.985 }}
                transition={{ type: "spring", stiffness: 500, damping: 32 }}
                disabled={disabled}
                onClick={() => onChange({ selected_id: opt.id })}
                className={clsx(
                  "qmath-option-math flex items-center gap-4 px-5 py-4 rounded-2xl border text-left transition-colors min-h-[68px]",
                  active
                    ? "bg-[#EBF9EF] border-[#16A34A] ring-2 ring-[#16A34A]/20 text-[#14261C]"
                    : "bg-white border-[#DCE7DE] border-b-[3px] border-b-[#C9DACD] hover:bg-[#F7FAF7] text-[#18221D]",
                  disabled && "opacity-75 pointer-events-none"
                )}
              >
                <span
                  className={clsx(
                    "w-9 h-9 rounded-xl flex items-center justify-center font-bold text-sm shrink-0 transition-colors",
                    active
                      ? "bg-[#16A34A] text-white"
                      : "bg-[#EFF5F0] text-[#45564D]"
                  )}
                >
                  {opt.id || idx + 1}
                </span>
                <span className="text-[19px] sm:text-[21px] font-semibold">
                  <MathText text={opt.label_md} />
                </span>
              </motion.button>
            );
          })}
        </div>
      )}

      {/* 2. FILL BLANK + Clean Touch Keypad */}
      {question.question_type === "fill_blank" && (
        <div className="space-y-4 pt-2 max-w-md mx-auto">
          <div className="flex items-center gap-3">
            <input
              type="text"
              disabled={disabled}
              value={value?.value || ""}
              onChange={(e) => onChange({ value: e.target.value })}
              placeholder={question.content_json?.placeholder || "Nhập đáp số..."}
              className="flex-1 text-center text-3xl font-bold py-3.5 px-4 rounded-2xl border-2 border-[#BDD5C4] bg-white text-[#18221D] focus:outline-none focus:border-[#16A34A] focus:ring-4 focus:ring-emerald-100 transition-all"
            />
            {question.content_json?.unit_label && (
              <span className="text-xl font-semibold text-[#18221D] bg-[#EFF5F0] px-4 py-4 rounded-2xl border border-[#DCE7DE]">
                {question.content_json.unit_label}
              </span>
            )}
          </div>

          {String(value?.value || "").includes("/") && (
            <div className="text-center text-base text-[#15803D] font-medium">
              Phân số vừa nhập:{" "}
              <MathText
                text={`$\\frac{${String(value?.value).split("/")[0] || "?"}}{${
                  String(value?.value).split("/")[1] || "?"
                }}$`}
              />
            </div>
          )}

          {!disabled && (
            <div className="grid grid-cols-6 gap-2 bg-[#F2F7F3] p-2.5 rounded-2xl border border-[#DCE7DE]">
              {["1", "2", "3", "4", "5", "6", "7", "8", "9", "0", ",", "/"].map((key) => (
                <motion.button
                  key={key}
                  type="button"
                  whileTap={{ scale: 0.94 }}
                  onClick={() => onChange({ value: `${value?.value || ""}${key}` })}
                  className="h-12 rounded-xl bg-white border border-[#DCE7DE] border-b-2 font-bold text-xl text-[#18221D] hover:bg-emerald-50"
                >
                  {key}
                </motion.button>
              ))}
              <motion.button
                type="button"
                whileTap={{ scale: 0.97 }}
                onClick={() => onChange({ value: String(value?.value || "").slice(0, -1) })}
                className="col-span-6 h-10 rounded-xl bg-[#DCFCE7]/90 hover:bg-[#BCE5C9]/80 text-[#14532D] font-semibold text-sm flex items-center justify-center gap-1.5"
              >
                <Delete className="w-4 h-4" /> Xóa 1 ký tự
              </motion.button>
            </div>
          )}
        </div>
      )}

      {/* 3. TRUE / FALSE */}
      {question.question_type === "true_false" && (
        <div className="space-y-4">
          {question.content_json?.statement_md && (
            <div className="qmath-prompt-math p-5 rounded-2xl bg-[#F7FAF7] border border-[#DCE7DE] text-xl font-semibold text-[#18221D]">
              <MathText text={question.content_json.statement_md} />
            </div>
          )}
          <div className="grid grid-cols-2 gap-4 max-w-md mx-auto">
            {[
              { val: true, label: "Đúng", activeCls: "bg-[#16A34A] text-white border-[#15803D]" },
              { val: false, label: "Sai", activeCls: "bg-[#F59E0B] text-white border-[#D97706]" },
            ].map((btn) => {
              const active = value?.value === btn.val;
              return (
                <motion.button
                  key={String(btn.val)}
                  type="button"
                  whileTap={disabled ? undefined : { scale: 0.97 }}
                  disabled={disabled}
                  onClick={() => onChange({ value: btn.val })}
                  className={clsx(
                    "py-4 rounded-2xl font-bold text-xl border border-b-[3px] transition-colors",
                    active
                      ? btn.activeCls
                      : "bg-white border-[#DCE7DE] text-[#18221D] hover:bg-[#F7FAF7]"
                  )}
                >
                  {btn.label}
                </motion.button>
              );
            })}
          </div>
        </div>
      )}

      {/* 4. MATCHING */}
      {question.question_type === "matching" && (
        <div className="space-y-3">
          <p className="text-sm font-medium text-[#52635A]">
            Chạm một thẻ bên trái rồi chạm thẻ tương ứng bên phải để ghép cặp.
          </p>
          <div className="grid grid-cols-2 gap-3.5 sm:gap-5">
            <div className="space-y-2.5">
              {(question.content_json?.left_items || []).map((item: any, idx: number) => {
                const pairs = value?.pairs || {};
                const pairedRight = pairs[item.id];
                const isSelected = selectedLeft === item.id;
                return (
                  <motion.button
                    key={item.id}
                    type="button"
                    whileTap={disabled ? undefined : { scale: 0.98 }}
                    disabled={disabled}
                    onClick={() => setSelectedLeft(item.id)}
                    className={clsx(
                      "qmath-option-math w-full p-4 rounded-2xl border border-b-[3px] text-left font-semibold text-lg transition-colors min-h-[60px] flex items-center justify-between",
                      isSelected
                        ? "bg-[#EBF9EF] border-[#16A34A] ring-2 ring-[#86EFAC]"
                        : pairedRight
                        ? PAIR_COLORS[idx % PAIR_COLORS.length]
                        : "bg-white border-[#DCE7DE] hover:bg-[#F7FAF7]"
                    )}
                  >
                    <MathText text={item.label_md} />
                    {pairedRight && <CheckCircle2 className="w-4 h-4 shrink-0" />}
                  </motion.button>
                );
              })}
            </div>

            <div className="space-y-2.5">
              {(question.content_json?.right_items || []).map((rItem: any) => {
                const pairs: Record<string, string> = value?.pairs || {};
                const leftItems = question.content_json?.left_items || [];
                const matchedLeftIdx = leftItems.findIndex((li: any) => pairs[li.id] === rItem.id);
                return (
                  <motion.button
                    key={rItem.id}
                    type="button"
                    whileTap={disabled || !selectedLeft ? undefined : { scale: 0.98 }}
                    disabled={disabled || !selectedLeft}
                    onClick={() => {
                      if (!selectedLeft) return;
                      const nextPairs = { ...pairs };
                      Object.keys(nextPairs).forEach((k) => {
                        if (nextPairs[k] === rItem.id) delete nextPairs[k];
                      });
                      nextPairs[selectedLeft] = rItem.id;
                      onChange({ pairs: nextPairs });
                      setSelectedLeft(null);
                    }}
                    className={clsx(
                      "qmath-option-math w-full p-4 rounded-2xl border border-b-[3px] text-left font-semibold text-lg transition-colors min-h-[60px]",
                      matchedLeftIdx >= 0
                        ? PAIR_COLORS[matchedLeftIdx % PAIR_COLORS.length]
                        : selectedLeft
                        ? "bg-white border-[#16A34A] hover:bg-[#EBF9EF]"
                        : "bg-white border-[#DCE7DE] opacity-90"
                    )}
                  >
                    <MathText text={rItem.label_md} />
                  </motion.button>
                );
              })}
            </div>
          </div>
        </div>
      )}

      {/* 5. ORDERING */}
      {question.question_type === "ordering" && (
        <div className="space-y-3 max-w-lg mx-auto">
          {question.content_json?.direction_hint && (
            <p className="text-sm font-semibold text-[#15803D] bg-[#EBF9EF] px-3.5 py-1.5 rounded-xl inline-block">
              Thứ tự: {question.content_json.direction_hint}
            </p>
          )}
          <div className="space-y-2.5">
            {(value?.ordered_ids || (question.content_json?.items || []).map((i: any) => i.id)).map(
              (itemId: string, idx: number, arr: string[]) => {
                const itemObj = (question.content_json?.items || []).find((i: any) => i.id === itemId);
                if (!itemObj) return null;
                const move = (delta: number) => {
                  const target = idx + delta;
                  if (target < 0 || target >= arr.length) return;
                  const next = [...arr];
                  [next[idx], next[target]] = [next[target], next[idx]];
                  onChange({ ordered_ids: next });
                };
                return (
                  <motion.div
                    layout
                    transition={{ type: "spring", stiffness: 450, damping: 32 }}
                    key={itemId}
                    className="qmath-option-math flex items-center justify-between gap-3 px-4 py-3.5 rounded-2xl bg-white border border-[#DCE7DE] border-b-[3px]"
                  >
                    <div className="flex items-center gap-3.5">
                      <span className="w-8 h-8 rounded-xl bg-emerald-50 text-emerald-700 font-bold flex items-center justify-center text-sm">
                        {idx + 1}
                      </span>
                      <span className="text-xl font-semibold">
                        <MathText text={itemObj.label_md} />
                      </span>
                    </div>
                    {!disabled && (
                      <div className="flex items-center gap-1.5">
                        <button
                          type="button"
                          disabled={idx === 0}
                          onClick={() => move(-1)}
                          className="p-2 rounded-xl bg-[#F2F7F3] hover:bg-emerald-100 disabled:opacity-30 transition-colors"
                          aria-label="Đưa lên trên"
                        >
                          <ArrowUp className="w-4 h-4" />
                        </button>
                        <button
                          type="button"
                          disabled={idx === arr.length - 1}
                          onClick={() => move(1)}
                          className="p-2 rounded-xl bg-[#F2F7F3] hover:bg-emerald-100 disabled:opacity-30 transition-colors"
                          aria-label="Đưa xuống dưới"
                        >
                          <ArrowDown className="w-4 h-4" />
                        </button>
                      </div>
                    )}
                  </motion.div>
                );
              }
            )}
          </div>
        </div>
      )}
    </div>
  );
}
