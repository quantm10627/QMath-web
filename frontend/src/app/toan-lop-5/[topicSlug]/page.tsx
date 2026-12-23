"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { useParams } from "next/navigation";
import { ArrowLeft, BookOpen, Play } from "lucide-react";
import { PublicHeader } from "@/components/layout/PublicHeader";
import { QButton } from "@/components/ui/QButton";
import { apiFetch } from "@/lib/api";

export default function TopicDetailSeoPage() {
  const params = useParams();
  const slug = String(params?.topicSlug || "");
  const [topic, setTopic] = useState<any>(null);

  useEffect(() => {
    if (slug) {
      apiFetch(`/learn/topics/${slug}`).then(setTopic).catch(() => {});
    }
  }, [slug]);

  return (
    <div className="min-h-screen bg-[#F8FAFC]">
      <PublicHeader />
      <main className="max-w-4xl mx-auto px-4 py-10 space-y-6">
        <Link href="/toan-lop-5" className="inline-flex items-center gap-1.5 text-sm font-bold text-slate-600 hover:text-emerald-600">
          <ArrowLeft className="w-4 h-4" /> Quay lại danh sách 8 Chương Toán Lớp 5
        </Link>

        {topic ? (
          <>
            <header className="q-card p-7 border-l-8" style={{ borderLeftColor: topic.color_hex }}>
              <span className="text-xs font-black uppercase tracking-wider text-slate-500">{topic.code} • Toán Lớp 5</span>
              <h1 className="font-display font-black text-3xl text-slate-900 mt-1">{topic.title}</h1>
              <p className="text-slate-600 mt-2">{topic.description}</p>
            </header>

            <div className="space-y-4">
              {(topic.lessons || []).map((lesson: any, idx: number) => (
                <article key={lesson.id} className="q-card p-5 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
                  <div className="space-y-1.5">
                    <div className="flex items-center gap-2">
                      <span className="w-7 h-7 rounded-xl bg-emerald-100 text-emerald-800 font-display font-black text-sm flex items-center justify-center">
                        {idx + 1}
                      </span>
                      <h2 className="font-display font-black text-lg text-slate-900">{lesson.title}</h2>
                    </div>
                    <p className="text-sm text-slate-600">{lesson.summary}</p>
                    <div className="flex flex-wrap gap-2 pt-1 text-xs">
                      {Object.entries(lesson.mappings || {}).map(([tb, lbl]) => (
                        <span key={tb} className="px-2.5 py-1 rounded-lg bg-slate-100 text-slate-700 font-semibold flex items-center gap-1">
                          <BookOpen className="w-3.5 h-3.5 text-[#16A34A]" /> {tb}: {String(lbl)}
                        </span>
                      ))}
                    </div>
                  </div>
                  <Link href="/hoc" className="shrink-0">
                    <QButton size="sm" variant="emerald">
                      <Play className="w-4 h-4" /> Luyện bài này
                    </QButton>
                  </Link>
                </article>
              ))}
            </div>
          </>
        ) : (
          <div className="q-card p-10 text-center text-slate-500 font-semibold">Đang tải thông tin chương học...</div>
        )}
      </main>
    </div>
  );
}
