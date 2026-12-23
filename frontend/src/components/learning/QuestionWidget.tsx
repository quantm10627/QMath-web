"use client";

import React, { useEffect, useMemo, useState } from "react";
import { motion } from "framer-motion";
import { ArrowDown, ArrowUp, CheckCircle2, Delete, RotateCcw } from "lucide-react";
import { clsx } from "clsx";
import { MathText } from "@/components/ui/MathText";
import { GeometryRenderer } from "@/components/ui/GeometryRenderer";

export type QuestionType =
  | "mcq"
  | "fill_blank"
  | "matching"
  | "ordering"
  | "true_false"
  | "inline_blank"
  | "compare_sign"
  | "table_fill"
  | "word_bank";

export interface StudentQuestion {
  id: string;
  question_type: QuestionType;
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

const QUESTION_TYPE_LABELS: Record<QuestionType, string> = {
  mcq: "Trắc nghiệm",
  fill_blank: "Điền đáp số",
  inline_blank: "Điền vào ô trống",
  compare_sign: "Điền dấu > < =",
  table_fill: "Điền vào bảng",
  word_bank: "Ghép thẻ hoàn thành",
  matching: "Ghép cặp tương ứng",
  ordering: "Sắp xếp thứ tự",
  true_false: "Đúng / Sai",
};

/** Helper to check if student has entered enough data to enable "Kiểm tra". */
export function isQuestionAnswerReady(
  question: StudentQuestion | null,
  value: Record<string, any> | null
): boolean {
  if (!question || !value) return false;
  switch (question.question_type) {
    case "mcq":
      return Boolean(value.selected_id);
    case "fill_blank":
      return String(value.value || "").trim().length > 0;
    case "true_false":
      return typeof value.value === "boolean";
    case "compare_sign":
      return [">", "<", "="].includes(String(value.sign || ""));
    case "inline_blank": {
      const segments: any[] = question.content_json?.segments || [];
      const blankIds = segments.filter((s) => s.type === "blank").map((s) => s.id);
      const blanks = value.blanks || {};
      return blankIds.length > 0 && blankIds.every((id) => String(blanks[id] || "").trim().length > 0);
    }
    case "table_fill": {
      const rows: any[][] = question.content_json?.rows || [];
      const cellIds: string[] = [];
      rows.forEach((row) =>
        row.forEach((cell) => {
          if (cell && typeof cell === "object" && cell.blank_id) cellIds.push(cell.blank_id);
        })
      );
      const cells = value.cells || {};
      return cellIds.length > 0 && cellIds.every((id) => String(cells[id] || "").trim().length > 0);
    }
    case "word_bank": {
      const segments: any[] = question.content_json?.segments || [];
      const slotCount = segments.filter((s) => s.type === "slot").length;
      const slots: Array<string | null> = value.slots || [];
      return slotCount > 0 && slots.length === slotCount && slots.every((s) => Boolean(s));
    }
    case "matching": {
      const leftCount = (question.content_json?.left_items || []).length;
      const pairs = value.pairs || {};
      return leftCount > 0 && Object.keys(pairs).length === leftCount;
    }
    case "ordering":
      return Array.isArray(value.ordered_ids) && value.ordered_ids.length > 0;
    default:
      return true;
  }
}

export function QuestionWidget({ question, value, onChange, disabled = false }: QuestionWidgetProps) {
  const [selectedLeft, setSelectedLeft] = useState<string | null>(null);
  const [activeFieldId, setActiveFieldId] = useState<string | null>(null);

  // Extract ordered blank/cell IDs for keyboard & touch-keypad auto-targeting
  const orderedBlankIds = useMemo(() => {
    if (question.question_type === "inline_blank") {
      return (question.content_json?.segments || [])
        .filter((s: any) => s.type === "blank")
        .map((s: any) => String(s.id));
    }
    if (question.question_type === "table_fill") {
      const ids: string[] = [];
      (question.content_json?.rows || []).forEach((row: any[]) =>
        row.forEach((cell: any) => {
          if (cell && typeof cell === "object" && cell.blank_id) {
            ids.push(String(cell.blank_id));
          }
        })
      );
      return ids;
    }
    return [];
  }, [question]);

  useEffect(() => {
    setSelectedLeft(null);
    setActiveFieldId(orderedBlankIds[0] || null);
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

  const typeLabel = QUESTION_TYPE_LABELS[question.question_type] || "Bài tập";

  // Helper to update a single inline_blank or table_fill field
  const updateMultiField = (fieldKey: "blanks" | "cells", id: string, nextVal: string) => {
    const currentMap = { ...(value?.[fieldKey] || {}) };
    currentMap[id] = nextVal;
    onChange({ [fieldKey]: currentMap });
  };

  const handleTouchKeyForMulti = (fieldKey: "blanks" | "cells", key: string) => {
    const targetId = activeFieldId || orderedBlankIds[0];
    if (!targetId) return;
    const cur = String(value?.[fieldKey]?.[targetId] || "");
    if (key === "BACKSPACE") {
      updateMultiField(fieldKey, targetId, cur.slice(0, -1));
    } else if (key === "NEXT") {
      const idx = orderedBlankIds.indexOf(targetId);
      if (idx >= 0 && orderedBlankIds.length > 1) {
        setActiveFieldId(orderedBlankIds[(idx + 1) % orderedBlankIds.length]);
      }
    } else {
      updateMultiField(fieldKey, targetId, `${cur}${key}`);
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center gap-2">
        <span className={clsx("text-xs font-semibold px-3 py-1 rounded-full border", tierLabel.cls)}>
          {tierLabel.text}
        </span>
        <span className="text-xs font-semibold px-3 py-1 rounded-full bg-white text-[#4B6356] border border-[#DCECE1]">
          {typeLabel}
        </span>
      </div>

      {/* Prompt with +25% clearer numbers */}
      <div className="qmath-prompt-math text-[20px] sm:text-[23px] font-semibold text-[#18221D] leading-relaxed">
        <MathText text={question.prompt_md} />
      </div>

      {/* Dynamic Animated SVG Geometry / Textbook Visuals */}
      <GeometryRenderer spec={question.svg_spec_json} />

      {/* =====================================================================
          1. MCQ — enlarged, clean numeric typography
         ===================================================================== */}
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

      {/* =====================================================================
          2. FILL BLANK + Clean Touch Keypad
         ===================================================================== */}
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

      {/* =====================================================================
          3. NEW: INLINE BLANK — Điền trực tiếp vào ô trống trong phép tính / câu văn
         ===================================================================== */}
      {question.question_type === "inline_blank" && (
        <div className="space-y-5 pt-1">
          <div className="qmath-prompt-math p-6 sm:p-7 rounded-3xl bg-[#F7FBF8] border border-[#DCECE1] flex flex-wrap items-center justify-center gap-x-2.5 gap-y-4 text-[22px] sm:text-[26px] font-bold text-[#14261C] leading-relaxed">
            {(question.content_json?.segments || []).map((seg: any, idx: number) => {
              if (seg.type === "text") {
                return (
                  <span key={idx} className="inline-flex items-center">
                    <MathText text={seg.content} />
                  </span>
                );
              }
              const bId = String(seg.id);
              const val = value?.blanks?.[bId] || "";
              const isActive = activeFieldId === bId;
              return (
                <span key={bId} className="inline-flex items-center gap-1.5">
                  <input
                    type="text"
                    disabled={disabled}
                    value={val}
                    onFocus={() => setActiveFieldId(bId)}
                    onChange={(e) => updateMultiField("blanks", bId, e.target.value)}
                    placeholder={seg.placeholder || "?"}
                    style={{ width: `${Math.max(4.4, (seg.width_chars || 5) * 0.95)}rem` }}
                    className={clsx(
                      "text-center font-bold text-2xl sm:text-[26px] py-2 px-2.5 rounded-2xl border-2 transition-all bg-white text-[#14261C] focus:outline-none",
                      isActive
                        ? "border-[#16A34A] ring-4 ring-[#16A34A]/20"
                        : val
                        ? "border-[#15803D] bg-[#EBF9EF]"
                        : "border-dashed border-[#16A34A]/70 hover:border-[#16A34A]"
                    )}
                  />
                  {seg.unit && (
                    <span className="text-lg font-semibold text-[#4B6356]">{seg.unit}</span>
                  )}
                </span>
              );
            })}
          </div>

          {!disabled && (
            <div className="max-w-md mx-auto grid grid-cols-6 gap-2 bg-[#F2F7F3] p-2.5 rounded-2xl border border-[#DCE7DE]">
              {["1", "2", "3", "4", "5", "6", "7", "8", "9", "0", ",", "/"].map((key) => (
                <motion.button
                  key={key}
                  type="button"
                  whileTap={{ scale: 0.94 }}
                  onClick={() => handleTouchKeyForMulti("blanks", key)}
                  className="h-11 rounded-xl bg-white border border-[#DCE7DE] border-b-2 font-bold text-xl text-[#18221D] hover:bg-emerald-50"
                >
                  {key}
                </motion.button>
              ))}
              <motion.button
                type="button"
                whileTap={{ scale: 0.97 }}
                onClick={() => handleTouchKeyForMulti("blanks", "BACKSPACE")}
                className={clsx(
                  "h-10 rounded-xl bg-[#DCFCE7]/90 hover:bg-[#BCE5C9]/80 text-[#14532D] font-semibold text-sm flex items-center justify-center gap-1.5",
                  orderedBlankIds.length > 1 ? "col-span-3" : "col-span-6"
                )}
              >
                <Delete className="w-4 h-4" /> Xóa 1 ký tự
              </motion.button>
              {orderedBlankIds.length > 1 && (
                <motion.button
                  type="button"
                  whileTap={{ scale: 0.97 }}
                  onClick={() => handleTouchKeyForMulti("blanks", "NEXT")}
                  className="col-span-3 h-10 rounded-xl bg-[#16A34A] hover:bg-[#15803D] text-white font-semibold text-sm"
                >
                  Chuyển ô tiếp →
                </motion.button>
              )}
            </div>
          )}
        </div>
      )}

      {/* =====================================================================
          4. NEW: COMPARE SIGN (> < =) WITH LIVE ANIMATED BALANCE SCALE!
         ===================================================================== */}
      {question.question_type === "compare_sign" && (
        <div className="space-y-5 pt-1">
          {/* Animated Balance Scale SVG responding to student's chosen sign */}
          <div className="flex flex-col items-center justify-center py-4 px-4 rounded-3xl bg-[#F7FBF8] border border-[#DCECE1] space-y-4">
            <div className="w-full max-w-lg grid grid-cols-[1fr_auto_1fr] items-center gap-3 sm:gap-5">
              <motion.div
                animate={{
                  y: value?.sign === ">" ? 8 : value?.sign === "<" ? -8 : 0,
                }}
                transition={{ type: "spring", stiffness: 260, damping: 20 }}
                className="qmath-option-math px-4 py-4 rounded-2xl bg-white border-2 border-[#DCECE1] text-center font-bold text-2xl sm:text-[26px] text-[#14261C] shadow-sm"
              >
                <MathText text={question.content_json?.left_md || ""} />
              </motion.div>

              <div
                className={clsx(
                  "w-14 h-14 sm:w-16 sm:h-16 rounded-2xl border-2 flex items-center justify-center font-black text-3xl transition-colors",
                  value?.sign
                    ? "bg-[#16A34A] border-[#15803D] text-white shadow-sm"
                    : "bg-white border-dashed border-[#16A34A] text-[#16A34A]"
                )}
              >
                {value?.sign || "?"}
              </div>

              <motion.div
                animate={{
                  y: value?.sign === "<" ? 8 : value?.sign === ">" ? -8 : 0,
                }}
                transition={{ type: "spring", stiffness: 260, damping: 20 }}
                className="qmath-option-math px-4 py-4 rounded-2xl bg-white border-2 border-[#DCECE1] text-center font-bold text-2xl sm:text-[26px] text-[#14261C] shadow-sm"
              >
                <MathText text={question.content_json?.right_md || ""} />
              </motion.div>
            </div>

            {/* Balance beam SVG */}
            <svg viewBox="0 0 280 58" className="w-56 h-12 overflow-visible">
              <motion.g
                animate={{
                  rotate: value?.sign === ">" ? -9 : value?.sign === "<" ? 9 : 0,
                }}
                transition={{ type: "spring", stiffness: 220, damping: 18 }}
                style={{ transformOrigin: "140px 24px" }}
              >
                <line x1="36" y1="24" x2="244" y2="24" stroke="#15803D" strokeWidth="5" strokeLinecap="round" />
                <circle cx="44" cy="24" r="6" fill="#22C55E" />
                <circle cx="236" cy="24" r="6" fill="#22C55E" />
              </motion.g>
              <polygon points="140,22 122,52 158,52" fill="#166534" />
              <circle cx="140" cy="24" r="5" fill="#FACC15" />
            </svg>
          </div>

          <div className="grid grid-cols-3 gap-3.5 max-w-md mx-auto">
            {[
              { sign: ">", caption: "Lớn hơn" },
              { sign: "=", caption: "Bằng nhau" },
              { sign: "<", caption: "Bé hơn" },
            ].map((opt) => {
              const active = value?.sign === opt.sign;
              return (
                <motion.button
                  key={opt.sign}
                  type="button"
                  whileTap={disabled ? undefined : { scale: 0.96 }}
                  disabled={disabled}
                  onClick={() => onChange({ sign: opt.sign })}
                  className={clsx(
                    "py-3.5 px-3 rounded-2xl border border-b-[3px] flex flex-col items-center justify-center transition-colors",
                    active
                      ? "bg-[#16A34A] border-[#15803D] text-white"
                      : "bg-white border-[#DCECE1] hover:bg-[#EBF9EF] text-[#14261C]"
                  )}
                >
                  <span className="text-3xl font-black leading-none">{opt.sign}</span>
                  <span className={clsx("text-xs font-semibold mt-1", active ? "text-white/90" : "text-[#4B6356]")}>
                    {opt.caption}
                  </span>
                </motion.button>
              );
            })}
          </div>
        </div>
      )}

      {/* =====================================================================
          5. NEW: TABLE FILL — Điền vào bảng số liệu chuẩn SGK Toán 5
         ===================================================================== */}
      {question.question_type === "table_fill" && (
        <div className="space-y-4 pt-1">
          <div className="overflow-x-auto rounded-2xl border border-[#DCECE1] bg-white">
            <table className="w-full text-center border-collapse">
              <thead>
                <tr className="bg-[#EBF9EF] text-[#14532D] border-b border-[#DCECE1]">
                  {(question.content_json?.headers || []).map((h: string, idx: number) => (
                    <th key={idx} className="px-3.5 py-3 text-sm sm:text-base font-bold border-r last:border-r-0 border-[#DCECE1]">
                      <MathText text={h} />
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody className="divide-y divide-[#EBF3ED]">
                {(question.content_json?.rows || []).map((row: any[], rIdx: number) => (
                  <tr key={rIdx} className="bg-white">
                    {row.map((cell: any, cIdx: number) => {
                      if (cell && typeof cell === "object" && cell.blank_id) {
                        const cId = String(cell.blank_id);
                        const val = value?.cells?.[cId] || "";
                        const isActive = activeFieldId === cId;
                        return (
                          <td key={cIdx} className="p-2.5 border-r last:border-r-0 border-[#EBF3ED]">
                            <div className="inline-flex items-center justify-center gap-1.5">
                              <input
                                type="text"
                                disabled={disabled}
                                value={val}
                                onFocus={() => setActiveFieldId(cId)}
                                onChange={(e) => updateMultiField("cells", cId, e.target.value)}
                                placeholder={cell.placeholder || "?"}
                                className={clsx(
                                  "w-24 sm:w-28 text-center font-bold text-xl py-2 px-2 rounded-xl border-2 transition-all focus:outline-none",
                                  isActive
                                    ? "border-[#16A34A] ring-4 ring-[#16A34A]/20 bg-white"
                                    : val
                                    ? "border-[#15803D] bg-[#EBF9EF]"
                                    : "border-dashed border-[#16A34A]/70 bg-[#F7FBF8]"
                                )}
                              />
                              {cell.unit && <span className="text-sm font-semibold text-[#4B6356]">{cell.unit}</span>}
                            </div>
                          </td>
                        );
                      }
                      return (
                        <td
                          key={cIdx}
                          className="qmath-option-math px-3.5 py-3 text-lg sm:text-xl font-semibold text-[#14261C] border-r last:border-r-0 border-[#EBF3ED]"
                        >
                          <MathText text={String(cell)} />
                        </td>
                      );
                    })}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          {!disabled && (
            <div className="max-w-md mx-auto grid grid-cols-6 gap-2 bg-[#F2F7F3] p-2.5 rounded-2xl border border-[#DCE7DE]">
              {["1", "2", "3", "4", "5", "6", "7", "8", "9", "0", ",", "/"].map((key) => (
                <motion.button
                  key={key}
                  type="button"
                  whileTap={{ scale: 0.94 }}
                  onClick={() => handleTouchKeyForMulti("cells", key)}
                  className="h-11 rounded-xl bg-white border border-[#DCE7DE] border-b-2 font-bold text-xl text-[#18221D] hover:bg-emerald-50"
                >
                  {key}
                </motion.button>
              ))}
              <motion.button
                type="button"
                whileTap={{ scale: 0.97 }}
                onClick={() => handleTouchKeyForMulti("cells", "BACKSPACE")}
                className={clsx(
                  "h-10 rounded-xl bg-[#DCFCE7]/90 hover:bg-[#BCE5C9]/80 text-[#14532D] font-semibold text-sm flex items-center justify-center gap-1.5",
                  orderedBlankIds.length > 1 ? "col-span-3" : "col-span-6"
                )}
              >
                <Delete className="w-4 h-4" /> Xóa 1 ký tự
              </motion.button>
              {orderedBlankIds.length > 1 && (
                <motion.button
                  type="button"
                  whileTap={{ scale: 0.97 }}
                  onClick={() => handleTouchKeyForMulti("cells", "NEXT")}
                  className="col-span-3 h-10 rounded-xl bg-[#16A34A] hover:bg-[#15803D] text-white font-semibold text-sm"
                >
                  Chuyển ô tiếp →
                </motion.button>
              )}
            </div>
          )}
        </div>
      )}

      {/* =====================================================================
          6. NEW: WORD BANK — Chạm thẻ lắp phép tính / câu hoàn chỉnh
         ===================================================================== */}
      {question.question_type === "word_bank" && (() => {
        const segments: any[] = question.content_json?.segments || [];
        const bank: Array<{ id: string; label_md: string }> = question.content_json?.bank || [];
        const slotCount = segments.filter((s) => s.type === "slot").length;
        const currentSlots: Array<string | null> =
          Array.isArray(value?.slots) && value.slots.length === slotCount
            ? value.slots
            : Array(slotCount).fill(null);

        const usedIds = new Set(currentSlots.filter(Boolean) as string[]);

        const placeToken = (tokenId: string) => {
          const emptyIdx = currentSlots.findIndex((s) => !s);
          if (emptyIdx < 0) return;
          const next = [...currentSlots];
          next[emptyIdx] = tokenId;
          onChange({ slots: next });
        };

        const removeSlotAt = (slotIdx: number) => {
          const next = [...currentSlots];
          next[slotIdx] = null;
          onChange({ slots: next });
        };

        let slotCounter = -1;
        return (
          <div className="space-y-5 pt-1">
            {/* Sentence / Equation Frame with interactive slots */}
            <div className="qmath-prompt-math p-6 rounded-3xl bg-[#F7FBF8] border border-[#DCECE1] flex flex-wrap items-center justify-center gap-x-2.5 gap-y-3.5 text-[21px] sm:text-[24px] font-bold text-[#14261C] leading-relaxed">
              {segments.map((seg, idx) => {
                if (seg.type === "text") {
                  return (
                    <span key={idx}>
                      <MathText text={seg.content} />
                    </span>
                  );
                }
                slotCounter += 1;
                const sIdx = slotCounter;
                const placedId = currentSlots[sIdx];
                const token = bank.find((b) => b.id === placedId);
                return (
                  <motion.button
                    key={`slot-${sIdx}`}
                    type="button"
                    disabled={disabled || !placedId}
                    whileTap={!disabled && placedId ? { scale: 0.95 } : undefined}
                    onClick={() => removeSlotAt(sIdx)}
                    className={clsx(
                      "min-w-[74px] min-h-[48px] px-4 py-1.5 rounded-2xl border-2 font-bold text-xl transition-all inline-flex items-center justify-center",
                      token
                        ? "bg-[#16A34A] border-[#15803D] text-white shadow-sm"
                        : "bg-white border-dashed border-[#16A34A] text-[#8AA394]"
                    )}
                  >
                    {token ? <MathText text={token.label_md} /> : "?"}
                  </motion.button>
                );
              })}
            </div>

            {/* Tap-to-place Token Bank */}
            <div className="space-y-2.5">
              <div className="flex items-center justify-between text-xs font-semibold text-[#4B6356]">
                <span>Chạm vào thẻ bên dưới để điền vào ô trống (chạm ô đã điền để gỡ ra):</span>
                {!disabled && usedIds.size > 0 && (
                  <button
                    type="button"
                    onClick={() => onChange({ slots: Array(slotCount).fill(null) })}
                    className="inline-flex items-center gap-1 text-[#15803D] hover:underline"
                  >
                    <RotateCcw className="w-3.5 h-3.5" /> Chọn lại
                  </button>
                )}
              </div>
              <div className="flex flex-wrap justify-center gap-2.5">
                {bank.map((item) => {
                  const isUsed = usedIds.has(item.id);
                  return (
                    <motion.button
                      key={item.id}
                      type="button"
                      disabled={disabled || isUsed}
                      whileTap={!disabled && !isUsed ? { scale: 0.95 } : undefined}
                      onClick={() => placeToken(item.id)}
                      className={clsx(
                        "qmath-option-math px-5 py-3 rounded-2xl border border-b-[3px] font-bold text-xl transition-all",
                        isUsed
                          ? "bg-[#F1F8F3] border-[#DCECE1] text-[#A2B8AA] opacity-45 cursor-not-allowed"
                          : "bg-white border-[#DCECE1] hover:border-[#16A34A] hover:bg-[#EBF9EF] text-[#14261C]"
                      )}
                    >
                      <MathText text={item.label_md} />
                    </motion.button>
                  );
                })}
              </div>
            </div>
          </div>
        );
      })()}

      {/* =====================================================================
          7. TRUE / FALSE
         ===================================================================== */}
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
              { val: false, label: "Sai", activeCls: "bg-[#14261C] text-white border-black" },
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

      {/* =====================================================================
          8. MATCHING
         ===================================================================== */}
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

      {/* =====================================================================
          9. ORDERING
         ===================================================================== */}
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
