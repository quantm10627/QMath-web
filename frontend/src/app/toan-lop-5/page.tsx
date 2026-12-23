"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { ArrowRight, BookOpen, CheckCircle2, ListTree } from "lucide-react";
import { PublicHeader } from "@/components/layout/PublicHeader";
import { QButton } from "@/components/ui/QButton";
import { apiFetch, getCachedApi } from "@/lib/api";

const TEXTBOOKS = [
  { code: "KNTT", label: "Kết nối tri thức" },
  { code: "CTST", label: "Chân trời sáng tạo" },
  { code: "CD", label: "Cánh Diều" },
] as const;

const VERTICAL_TITLES: Record<string, string> = {
  C01: "Ôn tập & Bổ sung Phân số",
  C02: "Số thập phân & Đơn vị đo",
  C03: "Các phép tính số thập phân",
  C04: "Hình học phẳng",
  C05: "Tỉ số & Tỉ số phần trăm",
  C06: "Hình khối & Thể tích",
  C07: "Thời gian & Chuyển động",
  C08: "Ôn tập & Tư duy vào Lớp 6",
};

export default function Grade5CurriculumPage() {
  const [textbook, setTextbook] = useState<"KNTT" | "CTST" | "CD">("KNTT");
  const [data, setData] = useState<any>(() => getCachedApi(`/learn/grade-5/map?textbook=${textbook}`));
  const [activeCode, setActiveCode] = useState("C01");

  useEffect(() => {
    apiFetch(`/learn/grade-5/map?textbook=${textbook}`).then(setData).catch(() => {});
  }, [textbook]);

  const topics = data?.topics || [];

  useEffect(() => {
    if (!topics.length || typeof IntersectionObserver === "undefined") return;
    const observer = new IntersectionObserver(
      (entries) => {
        const visible = entries
          .filter((e) => e.isIntersecting)
          .sort((a, b) => a.boundingClientRect.top - b.boundingClientRect.top);
        if (visible[0]?.target?.id) {
          setActiveCode(visible[0].target.id.replace("public-chapter-", ""));
        }
      },
      { rootMargin: "-100px 0px -60% 0px", threshold: 0.05 }
    );
    topics.forEach((t: any) => {
      const el = document.getElementById(`public-chapter-${t.code}`);
      if (el) observer.observe(el);
    });
    return () => observer.disconnect();
  }, [topics]);

  const jumpTo = (code: string) => {
    setActiveCode(code);
    const el = document.getElementById(`public-chapter-${code}`);
    if (el) el.scrollIntoView({ behavior: "smooth", block: "start" });
  };

  return (
    <div className="min-h-screen bg-[#F7FBF8]">
      <PublicHeader />
      <main className="max-w-6xl mx-auto px-4 sm:px-6 py-10 space-y-8">
        <div className="flex flex-wrap items-end justify-between gap-4">
          <div className="space-y-2">
            <h1 className="text-3xl sm:text-4xl font-bold text-[#14261C] tracking-tight">
              Chương trình Toán Lớp 5
            </h1>
            <p className="text-[#4B6356] max-w-2xl">
              Tự động đồng bộ tên bài học theo cả 3 bộ sách giáo khoa phổ biến tại Việt Nam.
            </p>
          </div>
          <div className="flex flex-wrap gap-1.5 bg-white p-1.5 rounded-2xl border border-[#DCECE1]">
            {TEXTBOOKS.map((tb) => (
              <button
                key={tb.code}
                type="button"
                onClick={() => setTextbook(tb.code)}
                className={`px-3.5 py-1.5 rounded-xl font-semibold text-xs transition-colors ${
                  textbook === tb.code
                    ? "bg-[#16A34A] text-white"
                    : "text-[#4B6356] hover:bg-[#F1F8F3]"
                }`}
              >
                {tb.label}
              </button>
            ))}
          </div>
        </div>

        {/* 2-Column Layout with Sticky Vertical Table of Contents on Left */}
        <div className="grid grid-cols-1 md:grid-cols-[270px_minmax(0,1fr)] gap-7 items-start">
          {/* Sticky Vertical Mục Lục */}
          {topics.length > 0 && (
            <aside className="md:sticky md:top-24 q-card p-4 space-y-2.5">
              <div className="flex items-center justify-between px-1 pb-1 border-b border-[#EBF3ED]">
                <h2 className="font-bold text-sm text-[#14261C] flex items-center gap-2">
                  <ListTree className="w-4 h-4 text-[#16A34A]" /> Mục lục chương
                </h2>
                <span className="text-xs font-medium text-[#4B6356]">{topics.length} chương</span>
              </div>
              <nav className="flex flex-col gap-1.5">
                {topics.map((t: any, idx: number) => {
                  const isAct = activeCode === t.code;
                  return (
                    <button
                      key={t.code}
                      type="button"
                      onClick={() => jumpTo(t.code)}
                      className={`w-full flex items-center gap-2.5 px-3 py-2.5 rounded-2xl text-left transition-colors border ${
                        isAct
                          ? "bg-[#EBF9EF] text-[#15803D] border-[#BCE5C9] font-semibold"
                          : "bg-white text-[#334D3E] border-transparent hover:bg-[#F4FAF6] hover:text-[#14261C] font-medium"
                      }`}
                    >
                      <span
                        className={`w-6 h-6 rounded-lg text-xs font-bold flex items-center justify-center shrink-0 ${
                          isAct ? "bg-[#16A34A] text-white" : "bg-[#EFF6F1] text-[#4B6356]"
                        }`}
                      >
                        {idx + 1}
                      </span>
                      <span className="flex-1 text-xs leading-snug truncate">
                        {VERTICAL_TITLES[t.code] || t.title}
                      </span>
                    </button>
                  );
                })}
              </nav>
            </aside>
          )}

          {/* Right: 8 Chapters Content */}
          <div className="space-y-5">
            {topics.map((topic: any) => (
              <section
                key={topic.id}
                id={`public-chapter-${topic.code}`}
                className="q-card p-6 space-y-4 scroll-mt-24"
              >
                <div className="flex flex-wrap items-start justify-between gap-3">
                  <div>
                    <span className="inline-block text-xs font-bold px-2.5 py-1 rounded-full bg-[#EBF9EF] text-[#15803D] border border-[#BCE5C9] mb-2">
                      {topic.code}
                    </span>
                    <h2 className="font-bold text-xl text-[#14261C]">{topic.title}</h2>
                    <p className="text-sm text-[#4B6356] mt-1">{topic.description}</p>
                  </div>
                  <Link href={`/toan-lop-5/${topic.slug}`} prefetch>
                    <QButton size="sm" variant="ghost">
                      Chi tiết chương <ArrowRight className="w-4 h-4" />
                    </QButton>
                  </Link>
                </div>

                <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                  {(topic.lessons || []).map((lesson: any) => (
                    <div
                      key={lesson.id}
                      className="p-3.5 rounded-2xl bg-[#F7FBF8] border border-[#E2EFE6] flex items-start gap-3"
                    >
                      <BookOpen className="w-5 h-5 text-[#16A34A] shrink-0 mt-0.5" />
                      <div className="min-w-0">
                        <div className="font-semibold text-[#14261C] text-sm">{lesson.title}</div>
                        <div className="text-xs text-[#15803D] font-medium mt-0.5">{lesson.textbook_label}</div>
                        <div className="text-xs text-[#4B6356] mt-1">{lesson.summary}</div>
                      </div>
                    </div>
                  ))}
                </div>
              </section>
            ))}

            <div className="text-center pt-4">
              <Link href="/dang-nhap" prefetch>
                <QButton size="lg" variant="emerald">
                  <CheckCircle2 className="w-5 h-5" /> Vào lộ trình học tập ngay
                </QButton>
              </Link>
            </div>
          </div>
        </div>
      </main>
    </div>
  );
}
