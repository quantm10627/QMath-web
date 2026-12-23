"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { AnimatePresence, motion } from "framer-motion";
import {
  BookOpen,
  Check,
  ChevronDown,
  ChevronUp,
  Flame,
  Gift,
  ListTree,
  Play,
  Sparkles,
  Star,
  Trophy,
  X,
} from "lucide-react";
import { AppShell } from "@/components/layout/AppShell";
import { MascotPanda } from "@/components/ui/MascotPanda";
import { QButton } from "@/components/ui/QButton";
import { apiFetch, getCachedApi } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";
import { formatVnText } from "@/lib/vn-text";

const PATH_OFFSETS = [0, -44, -68, -24, 40, 68, 24];

const VERTICAL_TOPIC_TITLES: Record<string, string> = {
  C01: "Ôn tập & Bổ sung Phân số",
  C02: "Số thập phân & Đơn vị đo",
  C03: "Các phép tính số thập phân",
  C04: "Hình học phẳng",
  C05: "Tỉ số & Tỉ số phần trăm",
  C06: "Hình khối & Thể tích",
  C07: "Thời gian & Chuyển động",
  C08: "Ôn tập & Tư duy vào Lớp 6",
};

const HK1_CODES = new Set(["C01", "C02", "C03", "C04"]);

export default function StudentLearningMapPage() {
  const { user, refreshUser } = useAuth();
  const router = useRouter();
  const [semester, setSemester] = useState<"hk1" | "hk2">("hk1");
  const [mapData, setMapData] = useState<any>(() => getCachedApi("/learn/grade-5/map?textbook=KNTT"));
  const [summary, setSummary] = useState<any>(() => getCachedApi("/rewards/summary"));
  const [leaderboard, setLeaderboard] = useState<any>(() => getCachedApi("/rewards/leaderboard/weekly"));
  const [activeTopicCode, setActiveTopicCode] = useState<string>("C01");
  const [mobileTocOpen, setMobileTocOpen] = useState<boolean>(true);
  const [selectedLesson, setSelectedLesson] = useState<any>(null);
  const [claimingQuest, setClaimingQuest] = useState<string | null>(null);

  const loadData = async () => {
    const [m, s, lb] = await Promise.all([
      apiFetch("/learn/grade-5/map?textbook=KNTT"),
      apiFetch("/rewards/summary"),
      apiFetch("/rewards/leaderboard/weekly"),
    ]);
    setMapData(m);
    setSummary(s);
    setLeaderboard(lb);
  };

  useEffect(() => {
    if (user?.role === "student") {
      loadData().catch(() => {});
    }
  }, [user?.role]);

  // Highlight active chapter in the Vertical TOC while scrolling
  useEffect(() => {
    const topics = mapData?.topics || [];
    if (!topics.length || typeof IntersectionObserver === "undefined") return;
    const observer = new IntersectionObserver(
      (entries) => {
        const visible = entries
          .filter((e) => e.isIntersecting)
          .sort((a, b) => a.boundingClientRect.top - b.boundingClientRect.top);
        if (visible[0]?.target?.id) {
          setActiveTopicCode(visible[0].target.id.replace("chapter-", ""));
        }
      },
      { rootMargin: "-90px 0px -60% 0px", threshold: 0.05 }
    );

    topics.forEach((t: any) => {
      const el = document.getElementById(`chapter-${t.code}`);
      if (el) observer.observe(el);
    });
    return () => observer.disconnect();
  }, [mapData, semester]);

  const jumpToChapter = (code: string) => {
    setActiveTopicCode(code);
    const el = document.getElementById(`chapter-${code}`);
    if (el) {
      el.scrollIntoView({ behavior: "smooth", block: "start" });
    }
  };

  const claimChest = async (questId: string) => {
    setClaimingQuest(questId);
    try {
      await apiFetch(`/rewards/quests/${questId}/claim`, { method: "POST" });
      await Promise.all([loadData(), refreshUser()]);
    } finally {
      setClaimingQuest(null);
    }
  };

  const prof = user?.student_profile;
  const allTopics = mapData?.topics || [];
  const topics = allTopics.filter((t: any) =>
    semester === "hk1" ? HK1_CODES.has(t.code) : !HK1_CODES.has(t.code)
  );
  const chapterOffset = semester === "hk1" ? 0 : 4;

  const handleSemesterChange = (next: "hk1" | "hk2") => {
    setSemester(next);
    setActiveTopicCode(next === "hk1" ? "C01" : "C05");
  };

  const renderVerticalTocItems = (onItemClick?: () => void) => (
    <div className="flex flex-col gap-1.5">
      {topics.map((t: any, idx: number) => {
        const isAct = activeTopicCode === t.code;
        const allDone = t.total_lessons > 0 && t.completed_lessons >= t.total_lessons;
        return (
          <button
            key={t.code}
            type="button"
            onClick={() => {
              jumpToChapter(t.code);
              onItemClick?.();
            }}
            className={`group w-full flex items-center gap-2.5 px-3 py-2.5 rounded-2xl text-left transition-colors border ${
              isAct
                ? "bg-[#EBF9EF] text-[#15803D] border-[#BCE5C9] font-semibold"
                : "bg-white text-[#334D3E] border-transparent hover:bg-[#F4FAF6] hover:text-[#14261C] font-medium"
            }`}
          >
            <span
              className={`w-6 h-6 rounded-lg text-xs font-bold flex items-center justify-center shrink-0 transition-colors ${
                isAct
                  ? "bg-[#16A34A] text-white"
                  : allDone
                  ? "bg-[#DCFCE7] text-[#15803D]"
                  : "bg-[#EFF6F1] text-[#4B6356]"
              }`}
            >
              {allDone ? <Check className="w-3.5 h-3.5 stroke-[3]" /> : chapterOffset + idx + 1}
            </span>
            <span className="flex-1 text-xs leading-snug truncate">
              {VERTICAL_TOPIC_TITLES[t.code] || t.title}
            </span>
            <span
              className={`text-[11px] shrink-0 px-1.5 py-0.5 rounded-md ${
                isAct ? "bg-white/80 text-[#15803D] font-bold" : "text-[#647D6E]"
              }`}
            >
              {t.completed_lessons}/{t.total_lessons}
            </span>
          </button>
        );
      })}
    </div>
  );

  const rightPanel = (
    <>
      {/* 1. Pinned Vertical Chapter Table of Contents (Primary Quick-Jump) */}
      {topics.length > 0 && (
        <div className="q-card p-4 space-y-2.5">
          <div className="flex items-center justify-between px-1">
            <h3 className="font-bold text-sm text-[#14261C] flex items-center gap-2">
              <ListTree className="w-4 h-4 text-[#16A34A]" /> Mục lục {semester === "hk1" ? "Học kỳ 1" : "Học kỳ 2"}
            </h3>
            <span className="text-[11px] font-semibold text-[#4B6356]">{topics.length} chương</span>
          </div>
          {renderVerticalTocItems()}
        </div>
      )}

      {/* 2. Stats Card */}
      <div className="q-card p-4 space-y-3.5">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-1.5 font-bold text-sm text-[#15803D]">
            <Flame className="w-4 h-4 text-[#15803D] fill-[#16A34A]" />
            <span>{prof?.current_streak || 0} ngày liên tiếp</span>
          </div>
          <div className="flex items-center gap-1 px-2.5 py-1 rounded-xl bg-[#EBF9EF] border border-[#BCE5C9] font-bold text-[#15803D] text-xs">
            <Star className="w-3.5 h-3.5 fill-[#16A34A] text-[#166534]" />
            <span>{prof?.star_balance || 0}</span>
          </div>
        </div>
        <div className="space-y-1">
          <div className="flex justify-between text-xs font-medium text-[#4B6356]">
            <span>Cấp độ {prof?.level || 1}</span>
            <span>{prof?.total_xp || 0} XP</span>
          </div>
          <div className="h-2 rounded-full bg-[#EBF5EE] overflow-hidden">
            <div
              className="h-full bg-[#16A34A] rounded-full transition-all duration-500"
              style={{ width: `${Math.min(100, (prof?.total_xp || 0) % 100)}%` }}
            />
          </div>
        </div>
      </div>

      {/* 3. Daily Quests */}
      <div className="q-card p-4 space-y-3">
        <div className="flex items-center justify-between">
          <h3 className="font-bold text-sm text-[#14261C] flex items-center gap-1.5">
            <Sparkles className="w-4 h-4 text-[#166534]" /> Nhiệm vụ hôm nay
          </h3>
          <Link href="/nhiem-vu" prefetch className="text-xs font-semibold text-[#16A34A] hover:underline">
            Tất cả
          </Link>
        </div>

        <div className="space-y-2.5">
          {(summary?.daily_quests || []).map((q: any) => {
            const pct = Math.min(100, Math.round((q.current_value / Math.max(1, q.target_value)) * 100));
            return (
              <div key={q.id} className="p-2.5 rounded-2xl bg-[#F7FBF8] border border-[#E2EFE6] space-y-1.5">
                <div className="flex justify-between gap-2 text-xs font-medium text-[#14261C]">
                  <span>{q.title}</span>
                  <span className="text-[#16A34A] font-semibold shrink-0">
                    {q.current_value}/{q.target_value}
                  </span>
                </div>
                <div className="h-1.5 rounded-full bg-[#E2EFE6] overflow-hidden">
                  <div className="h-full bg-[#16A34A] rounded-full transition-all duration-500" style={{ width: `${pct}%` }} />
                </div>
                {q.is_completed && !q.chest_claimed && (
                  <QButton
                    size="sm"
                    variant="highlight"
                    fullWidth
                    disabled={claimingQuest === q.id}
                    onClick={() => claimChest(q.id)}
                  >
                    <Gift className="w-3.5 h-3.5" /> Mở Rương (+{q.reward_stars} Sao)
                  </QButton>
                )}
              </div>
            );
          })}
        </div>
      </div>

      {/* 4. Weekly Leaderboard */}
      <div className="q-card p-4 space-y-2.5">
        <div className="flex items-center justify-between">
          <h3 className="font-bold text-sm text-[#14261C] flex items-center gap-1.5">
            <Trophy className="w-4 h-4 text-[#166534]" /> Xếp hạng tuần
          </h3>
          <Link href="/xep-hang" prefetch className="text-xs font-semibold text-[#16A34A] hover:underline">
            Chi tiết
          </Link>
        </div>
        <div className="space-y-1.5">
          {(leaderboard?.entries || []).slice(0, 3).map((row: any) => (
            <div
              key={row.student_id}
              className={`flex items-center justify-between px-3 py-1.5 rounded-xl text-xs ${
                row.is_me ? "bg-[#EBF9EF] border border-[#BCE5C9] font-semibold" : "bg-[#F7FBF8]"
              }`}
            >
              <span className="truncate">
                <strong className="mr-1.5 text-[#16A34A]">#{row.rank}</strong>
                {row.display_name}
              </span>
              <span className="font-semibold text-[#15803D]">{row.weekly_xp} XP</span>
            </div>
          ))}
        </div>
      </div>
    </>
  );

  return (
    <AppShell requiredRole="student" rightPanel={rightPanel}>
      <div className="flex flex-wrap items-center justify-between gap-4 mb-6">
        <div>
          <h1 className="text-2xl sm:text-3xl font-bold text-[#14261C] tracking-tight">
            Lộ trình Toán Lớp 5
          </h1>
          <p className="text-sm text-[#4B6356] mt-0.5">
            {semester === "hk1"
              ? "Học kỳ 1 (SGK Tập 1): Phân số, Số thập phân, 4 phép tính và Hình học phẳng."
              : "Học kỳ 2 (SGK Tập 2): Tỉ số phần trăm, Hình khối, Thời gian – Chuyển động và Ôn tập Lớp 6."}
          </p>
        </div>

        {/* Dedicated 2-Semester Switcher (Học kỳ 1 / Học kỳ 2) */}
        <div className="inline-flex items-center gap-1.5 bg-white p-1.5 rounded-2xl border border-[#DCECE1] shadow-xs">
          <button
            type="button"
            onClick={() => handleSemesterChange("hk1")}
            className={`px-4 py-2 rounded-xl font-semibold text-xs sm:text-sm flex items-center gap-1.5 transition-colors ${
              semester === "hk1"
                ? "bg-[#16A34A] text-white"
                : "text-[#4B6356] hover:bg-[#F1F8F3]"
            }`}
          >
            <BookOpen className="w-3.5 h-3.5" /> Học kỳ 1 (Tập 1)
          </button>
          <button
            type="button"
            onClick={() => handleSemesterChange("hk2")}
            className={`px-4 py-2 rounded-xl font-semibold text-xs sm:text-sm flex items-center gap-1.5 transition-colors ${
              semester === "hk2"
                ? "bg-[#16A34A] text-white"
                : "text-[#4B6356] hover:bg-[#F1F8F3]"
            }`}
          >
            <BookOpen className="w-3.5 h-3.5" /> Học kỳ 2 (Tập 2)
          </button>
        </div>
      </div>

      {/* Mobile / Tablet Vertical Collapsible Chapter TOC (< 1024px) */}
      {topics.length > 0 && (
        <div className="lg:hidden q-card p-4 mb-6 space-y-2.5">
          <button
            type="button"
            onClick={() => setMobileTocOpen((v) => !v)}
            className="w-full flex items-center justify-between text-sm font-bold text-[#14261C]"
          >
            <span className="flex items-center gap-2">
              <ListTree className="w-4 h-4 text-[#16A34A]" /> Mục lục {semester === "hk1" ? "Học kỳ 1" : "Học kỳ 2"} ({topics.length} chương)
            </span>
            {mobileTocOpen ? <ChevronUp className="w-4 h-4" /> : <ChevronDown className="w-4 h-4" />}
          </button>
          {mobileTocOpen && renderVerticalTocItems(() => setMobileTocOpen(false))}
        </div>
      )}

      {/* Chapters & Winding Path */}
      <div className="space-y-10">
        {topics.map((topic: any, tIdx: number) => {
          const bannerBg = tIdx % 2 === 0 ? "#16A34A" : "#15803D";
          return (
            <section
              key={topic.id}
              id={`chapter-${topic.code}`}
              className="space-y-6 scroll-mt-20 lg:scroll-mt-8"
            >
              <div
                className="rounded-3xl p-5 sm:p-6 text-white flex items-center justify-between gap-4 shadow-sm"
                style={{ backgroundColor: bannerBg }}
              >
                <div className="space-y-1">
                  <div className="text-xs font-semibold opacity-90">
                    Hoàn thành {topic.completed_lessons}/{topic.total_lessons} bài
                  </div>
                  <h2 className="text-xl sm:text-2xl font-bold leading-snug">{formatVnText(topic.title)}</h2>
                  <p className="text-sm opacity-90 max-w-xl">{formatVnText(topic.description)}</p>
                </div>
                {tIdx === 0 && (
                  <div className="hidden sm:block shrink-0 bg-white/15 rounded-2xl p-1.5">
                    <MascotPanda
                      size={64}
                      mood="happy"
                      hatKey={prof?.equipped_hat_key}
                      glassesKey={prof?.equipped_glasses_key}
                      outfitKey={prof?.equipped_outfit_key}
                    />
                  </div>
                )}
              </div>

              <div className="flex flex-col items-center space-y-6 py-2">
                {(topic.lessons || []).map((lesson: any, lIdx: number) => {
                  const offset = PATH_OFFSETS[(tIdx * 4 + lIdx) % PATH_OFFSETS.length];
                  const stars = lesson.progress?.stars_earned || 0;
                  const completed = stars > 0;
                  return (
                    <div
                      key={lesson.id}
                      className="relative flex flex-col items-center"
                      style={{ transform: `translateX(${offset}px)` }}
                    >
                      {lesson.is_parent_assigned && (
                        <span className="mb-1.5 px-3 py-0.5 rounded-full bg-[#FEF9C3] text-[#854D0E] border border-[#FACC15] font-semibold text-xs">
                          Ba/Mẹ giao
                        </span>
                      )}

                      <button
                        type="button"
                        onClick={() =>
                          setSelectedLesson({ ...lesson, topicColor: bannerBg, topicTitle: topic.title })
                        }
                        className="w-[74px] h-[74px] rounded-full flex items-center justify-center border-b-[5px] shadow-md transition-transform duration-150 hover:scale-105 active:scale-95"
                        style={{
                          backgroundColor: completed ? "#16A34A" : bannerBg,
                          borderBottomColor: completed ? "#166534" : "rgba(20,38,28,0.28)",
                        }}
                      >
                        {completed ? (
                          <Check className="w-8 h-8 text-white stroke-[3]" />
                        ) : (
                          <Play className="w-7 h-7 text-white fill-white ml-0.5" />
                        )}
                      </button>

                      <div className="flex items-center gap-1 mt-2">
                        {[1, 2, 3].map((s) => (
                          <Star
                            key={s}
                            className={`w-4 h-4 ${
                              s <= stars ? "fill-[#16A34A] text-[#166534]" : "text-[#CBD5CE]"
                            }`}
                          />
                        ))}
                      </div>

                      <div className="text-center max-w-[260px] mt-1">
                        <div className="font-semibold text-sm text-[#14261C] leading-snug">
                          {formatVnText(lesson.title)}
                        </div>
                        <div className="text-xs text-[#4B6356] mt-0.5">{formatVnText(lesson.textbook_label)}</div>
                      </div>
                    </div>
                  );
                })}
              </div>
            </section>
          );
        })}
      </div>

      {/* Lesson Level Picker Modal */}
      <AnimatePresence>
        {selectedLesson && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            onClick={() => setSelectedLesson(null)}
            className="fixed inset-0 z-50 bg-slate-900/35 backdrop-blur-[2px] flex items-center justify-center p-4"
          >
            <motion.div
              initial={{ opacity: 0, scale: 0.96, y: 10 }}
              animate={{ opacity: 1, scale: 1, y: 0 }}
              exit={{ opacity: 0, scale: 0.96, y: 8 }}
              transition={{ duration: 0.18 }}
              onClick={(e) => e.stopPropagation()}
              className="q-card max-w-md w-full p-6 space-y-5"
            >
              <div className="flex items-start justify-between gap-3">
                <div>
                  <div className="text-xs font-semibold text-[#15803D]">{selectedLesson.textbook_label}</div>
                  <h3 className="font-bold text-xl text-[#14261C] mt-0.5">{selectedLesson.title}</h3>
                  <p className="text-sm text-[#4B6356] mt-1">{selectedLesson.summary}</p>
                </div>
                <button
                  type="button"
                  onClick={() => setSelectedLesson(null)}
                  className="p-1.5 rounded-xl hover:bg-[#F1F8F3]"
                  aria-label="Đóng"
                >
                  <X className="w-5 h-5" />
                </button>
              </div>

              <div className="space-y-2.5">
                <div className="text-xs font-semibold text-[#4B6356]">Chọn mức độ luyện tập:</div>
                {[
                  {
                    tier: "basic",
                    title: "Mức 1: Cơ bản",
                    desc: "Ôn công thức và phép tính trọng tâm trong sách giáo khoa.",
                    done: selectedLesson.progress?.basic_completed,
                  },
                  {
                    tier: "supplementary",
                    title: "Mức 2: Thực hành",
                    desc: "Bài toán thực tế gần gũi giúp hiểu sâu bản chất.",
                    done: selectedLesson.progress?.supplementary_completed,
                  },
                  {
                    tier: "advanced",
                    title: "Mức 3: Nâng cao",
                    desc: "Thử sức bài toán tư duy và ôn thi vào Lớp 6.",
                    done: selectedLesson.progress?.advanced_completed,
                  },
                ].map((ch) => (
                  <button
                    key={ch.tier}
                    type="button"
                    onClick={() => router.push(`/luyen-tap/${selectedLesson.id}?tier=${ch.tier}`)}
                    className="w-full p-4 rounded-2xl border border-[#DCECE1] hover:border-[#16A34A] hover:bg-[#F1FBF4] text-left transition-colors flex items-center justify-between gap-3"
                  >
                    <div>
                      <div className="font-bold text-sm text-[#14261C] flex items-center gap-1.5">
                        {ch.title}
                        {ch.done && <Check className="w-4 h-4 text-[#16A34A]" />}
                      </div>
                      <div className="text-xs text-[#4B6356] mt-0.5">{ch.desc}</div>
                    </div>
                    <Play className="w-5 h-5 text-[#16A34A] shrink-0" />
                  </button>
                ))}
              </div>
            </motion.div>
          </motion.div>
        )}
      </AnimatePresence>
    </AppShell>
  );
}
