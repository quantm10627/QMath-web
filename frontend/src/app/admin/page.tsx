"use client";

import React, { useEffect, useState } from "react";
import {
  CheckCircle2,
  Cpu,
  Database,
  FileWarning,
  History,
  ShieldCheck,
  Sparkles,
  Trash2,
  Users,
} from "lucide-react";
import { AppShell } from "@/components/layout/AppShell";
import { MathText } from "@/components/ui/MathText";
import { GeometryRenderer } from "@/components/ui/GeometryRenderer";
import { QButton } from "@/components/ui/QButton";
import { apiFetch } from "@/lib/api";

export default function AdminCmsPage() {
  const [tab, setTab] = useState<"overview" | "questions" | "generator" | "users">("questions");
  const [overview, setOverview] = useState<any>(null);
  const [questionsRes, setQuestionsRes] = useState<any>({ items: [], total: 0 });
  const [statusFilter, setStatusFilter] = useState<string>("");
  const [selectedQ, setSelectedQ] = useState<any>(null);
  const [reports, setReports] = useState<any[]>([]);
  const [users, setUsers] = useState<any[]>([]);
  const [auditLogs, setAuditLogs] = useState<any[]>([]);
  const [lessonsFlat, setLessonsFlat] = useState<any[]>([]);
  const [notice, setNotice] = useState<string | null>(null);

  // Generator forms
  const [genKey, setGenKey] = useState("triangle_area");
  const [genDiff, setGenDiff] = useState("basic");
  const [genCount, setGenCount] = useState(5);
  const [genAutoPub, setGenAutoPub] = useState(false);

  const [aiLessonId, setAiLessonId] = useState("");
  const [aiStyle, setAiStyle] = useState("kangaroo");
  const [aiHint, setAiHint] = useState("Hình học kết hợp tỉ số phần trăm");

  const loadAll = async (st = statusFilter) => {
    const qQuery = st ? `?status=${st}&page_size=40` : "?page_size=40";
    const [ov, qs, rep, us, al, mp] = await Promise.all([
      apiFetch("/admin/overview"),
      apiFetch(`/admin/questions${qQuery}`),
      apiFetch("/admin/reports"),
      apiFetch("/admin/users"),
      apiFetch("/admin/audit-logs"),
      apiFetch("/learn/grade-5/map"),
    ]);
    setOverview(ov);
    setQuestionsRes(qs);
    if (qs.items?.length && !selectedQ) setSelectedQ(qs.items[0]);
    setReports(rep);
    setUsers(us);
    setAuditLogs(al);
    const flat = (mp?.topics || []).flatMap((t: any) =>
      (t.lessons || []).map((l: any) => ({ id: l.id, title: `${t.code} - ${l.title}` }))
    );
    setLessonsFlat(flat);
    if (flat.length && !aiLessonId) setAiLessonId(String(flat[0].id));
  };

  useEffect(() => {
    loadAll(statusFilter).catch(() => {});
  }, [statusFilter]);

  const changeStatus = async (qId: string, nextStatus: string) => {
    await apiFetch(`/admin/questions/${qId}/status`, {
      method: "POST",
      body: JSON.stringify({ status: nextStatus }),
    });
    setNotice(`Đã chuyển trạng thái câu hỏi sang '${nextStatus}' và ghi nhận Audit Log!`);
    await loadAll(statusFilter);
    setSelectedQ((prev: any) => (prev?.id === qId ? { ...prev, status: nextStatus } : prev));
  };

  const runProcedural = async (e: React.FormEvent) => {
    e.preventDefault();
    const res = await apiFetch("/admin/generator/procedural", {
      method: "POST",
      body: JSON.stringify({
        generator_key: genKey,
        difficulty_tier: genDiff,
        count: Number(genCount),
        auto_publish: genAutoPub,
      }),
    });
    setNotice(`SymPy Procedural Generator đã sinh & xác thực thành công ${res.created_count} câu hỏi (${res.status})!`);
    setTab("questions");
    loadAll("");
  };

  const runAiAdvanced = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!aiLessonId) return;
    const res = await apiFetch("/admin/generator/ai-advanced", {
      method: "POST",
      body: JSON.stringify({
        lesson_id: Number(aiLessonId),
        style: aiStyle,
        topic_hint: aiHint,
      }),
    });
    setNotice(res.message);
    setStatusFilter("draft");
    setTab("questions");
    loadAll("draft");
  };

  return (
    <AppShell requiredRole="admin">
      <div className="space-y-6">
        <div>
          <h1 className="font-bold text-3xl text-[#14261C] flex items-center gap-2.5">
            <ShieldCheck className="w-8 h-8 text-[#16A34A]" /> Quản trị học liệu & Xưởng sinh bài
          </h1>
          <p className="text-sm text-slate-600 mt-1">
            Sinh câu hỏi tự động bằng Python SymPy / AI Nâng cao, duyệt quy trình Draft → Verified → Published và giám sát hệ thống.
          </p>
        </div>

        {/* KPI Bar */}
        {overview && (
          <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
            <div className="q-card p-4">
              <div className="text-xs font-bold text-slate-500">Câu hỏi Published</div>
              <div className="font-display font-black text-3xl text-emerald-600">
                {overview.questions_by_status?.published || 0}
              </div>
            </div>
            <div className="q-card p-4">
              <div className="text-xs font-bold text-slate-500">Chờ duyệt (Draft / Verified)</div>
              <div className="font-display font-black text-3xl text-[#15803D]">
                {(overview.questions_by_status?.draft || 0) + (overview.questions_by_status?.verified || 0)}
              </div>
            </div>
            <div className="q-card p-4">
              <div className="text-xs font-bold text-slate-500">Lượt hỏi AI hôm nay</div>
              <div className="font-bold text-3xl text-[#15803D]">{overview.ai_calls_today || 0}</div>
            </div>
            <div className="q-card p-4">
              <div className="text-xs font-bold text-slate-500">Báo lỗi chờ xử lý</div>
              <div className="font-bold text-3xl text-[#166534]">{overview.open_reports || 0}</div>
            </div>
          </div>
        )}

        {/* Tabs */}
        <div className="flex flex-wrap gap-2 bg-white p-1.5 rounded-2xl border-2 border-slate-200">
          {[
            { id: "questions", label: "Ngân hàng câu hỏi & Duyệt", icon: Database },
            { id: "generator", label: "Xưởng sinh bài (SymPy / AI)", icon: Cpu },
            { id: "overview", label: `Báo lỗi (${reports.filter((r) => r.status === "open").length})`, icon: FileWarning },
            { id: "users", label: "Người dùng & Audit Log", icon: Users },
          ].map((t) => {
            const Icon = t.icon;
            return (
              <button
                key={t.id}
                onClick={() => setTab(t.id as any)}
                className={`px-4 py-2 rounded-xl font-semibold text-sm flex items-center gap-1.5 transition-colors ${
                  tab === t.id ? "bg-[#16A34A] text-white" : "text-[#4B6356] hover:bg-[#F1F8F3]"
                }`}
              >
                <Icon className="w-4 h-4" /> {t.label}
              </button>
            );
          })}
        </div>

        {notice && <div className="p-4 rounded-2xl bg-emerald-50 border-2 border-emerald-300 text-emerald-900 font-bold text-sm">{notice}</div>}

        {/* TAB: QUESTION BANK & LIVE PREVIEW */}
        {tab === "questions" && (
          <div className="space-y-4">
            <div className="flex flex-wrap gap-2">
              {[
                { id: "", label: `Tất cả (${questionsRes.total})` },
                { id: "draft", label: "Draft (Chờ duyệt)" },
                { id: "verified", label: "Verified (SymPy đạt)" },
                { id: "published", label: "Published (Đang mở)" },
              ].map((f) => (
                <button
                  key={f.id}
                  onClick={() => setStatusFilter(f.id)}
                  className={`px-3.5 py-1.5 rounded-xl text-xs font-extrabold border-2 ${
                    statusFilter === f.id
                      ? "bg-slate-900 text-white border-slate-900"
                      : "bg-white text-slate-600 border-slate-200"
                  }`}
                >
                  {f.label}
                </button>
              ))}
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-2 gap-5 items-start">
              {/* List */}
              <div className="q-card divide-y divide-slate-100 max-h-[620px] overflow-y-auto">
                {(questionsRes.items || []).map((q: any) => (
                  <button
                    key={q.id}
                    type="button"
                    onClick={() => setSelectedQ(q)}
                    className={`w-full p-4 text-left hover:bg-slate-50 transition-colors space-y-1.5 ${
                      selectedQ?.id === q.id ? "bg-[#EBF9EF]" : ""
                    }`}
                  >
                    <div className="flex flex-wrap items-center gap-1.5 text-[11px] font-black uppercase">
                      <span
                        className={`px-2 py-0.5 rounded-full ${
                          q.status === "published"
                            ? "bg-emerald-100 text-emerald-800"
                            : q.status === "verified"
                            ? "bg-[#DCFCE7] text-[#15803D]"
                            : "bg-[#DCFCE7] text-[#15803D]"
                        }`}
                      >
                        {q.status}
                      </span>
                      <span className="px-2 py-0.5 rounded-full bg-slate-100 text-slate-600">{q.difficulty_tier}</span>
                      <span className="px-2 py-0.5 rounded-full bg-[#EBF9EF] text-[#15803D]">{q.source_type}</span>
                      {q.sympy_verified && <span className="text-emerald-600">✓ SymPy</span>}
                    </div>
                    <div className="text-sm font-semibold text-slate-800 line-clamp-2">{q.prompt_md}</div>
                  </button>
                ))}
              </div>

              {/* Live Preview & Approve Controls */}
              <div className="q-card p-6 space-y-4 lg:sticky lg:top-6">
                {selectedQ ? (
                  <>
                    <div className="flex items-center justify-between">
                      <span className="text-xs font-bold uppercase text-[#15803D]">
                        Xem trước như Học sinh (Live KaTeX + SVG)
                      </span>
                      <span className="text-xs font-bold text-slate-500">Loại: {selectedQ.question_type}</span>
                    </div>
                    <div className="p-4 rounded-2xl bg-slate-50 border border-slate-200 text-base font-bold">
                      <MathText text={selectedQ.prompt_md} />
                      <GeometryRenderer spec={selectedQ.svg_spec_json} />
                    </div>
                    <div className="text-xs space-y-1.5">
                      <div>
                        <strong>Đáp án chuẩn (answer_key_json):</strong>{" "}
                        <code className="bg-emerald-50 text-emerald-800 px-2 py-0.5 rounded">
                          {JSON.stringify(selectedQ.answer_key_json)}
                        </code>
                      </div>
                      {selectedQ.cached_hint_l1 && (
                        <div>
                          <strong>Gợi ý Socratic Tầng 1 (cached):</strong>{" "}
                          <MathText text={selectedQ.cached_hint_l1} />
                        </div>
                      )}
                    </div>

                    <div className="flex flex-wrap gap-2 pt-3 border-t border-slate-100">
                      {selectedQ.status !== "verified" && selectedQ.status !== "published" && (
                        <QButton size="sm" variant="sky" onClick={() => changeStatus(selectedQ.id, "verified")}>
                          <CheckCircle2 className="w-4 h-4" /> Xác nhận Verified
                        </QButton>
                      )}
                      {selectedQ.status !== "published" && (
                        <QButton size="sm" variant="emerald" onClick={() => changeStatus(selectedQ.id, "published")}>
                          <Sparkles className="w-4 h-4" /> Duyệt & Publish ngay
                        </QButton>
                      )}
                      {selectedQ.status === "published" && (
                        <QButton size="sm" variant="ghost" onClick={() => changeStatus(selectedQ.id, "draft")}>
                          Hạ về Draft
                        </QButton>
                      )}
                      <QButton
                        size="sm"
                        variant="danger"
                        onClick={async () => {
                          await apiFetch(`/admin/questions/${selectedQ.id}`, { method: "DELETE" });
                          setSelectedQ(null);
                          loadAll(statusFilter);
                        }}
                      >
                        <Trash2 className="w-4 h-4" /> Xóa
                      </QButton>
                    </div>
                  </>
                ) : (
                  <p className="text-sm text-slate-500">Chọn một câu hỏi bên trái để xem trước và phê duyệt.</p>
                )}
              </div>
            </div>
          </div>
        )}

        {/* TAB: GENERATOR STUDIO */}
        {tab === "generator" && (
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <form onSubmit={runProcedural} className="q-card p-6 space-y-4">
              <h2 className="font-display font-black text-xl text-slate-900 flex items-center gap-2">
                <Cpu className="w-5 h-5 text-emerald-600" /> Tầng 1: Procedural Math Generator (SymPy)
              </h2>
              <p className="text-xs text-slate-600">
                Sinh hàng loạt câu hỏi Toán Lớp 5 chuẩn xác 100%, kèm đáp án nhiễu sư phạm (nhầm dấu phẩy, quên chia 2...) và hình SVG tự động.
              </p>

              <select
                value={genKey}
                onChange={(e) => setGenKey(e.target.value)}
                className="w-full px-4 py-3 rounded-2xl border-2 border-slate-200 bg-white font-bold text-sm"
              >
                <option value="fraction_addition">C01: Cộng phân số (rút gọn tối giản)</option>
                <option value="decimal_operation">C03: Cộng / Trừ / Nhân số thập phân</option>
                <option value="triangle_area">C04: Diện tích Hình tam giác (+ SVG)</option>
                <option value="percentage_discount">C05: Tỉ số phần trăm giảm giá (+ Biểu đồ quạt)</option>
                <option value="box_volume">C06: Thể tích Hình hộp chữ nhật (+ SVG 3D)</option>
                <option value="uniform_motion">C07: Chuyển động ngược chiều gặp nhau (+ SVG)</option>
                <option value="advanced_area_percent">C08: Nâng cao Hình học + Phần trăm</option>
              </select>

              <div className="grid grid-cols-2 gap-3">
                <select
                  value={genDiff}
                  onChange={(e) => setGenDiff(e.target.value)}
                  className="px-4 py-3 rounded-2xl border-2 border-slate-200 bg-white font-bold text-sm"
                >
                  <option value="basic">Cơ bản</option>
                  <option value="supplementary">Bổ sung</option>
                  <option value="advanced">Nâng cao</option>
                </select>
                <input
                  type="number"
                  min={1}
                  max={25}
                  value={genCount}
                  onChange={(e) => setGenCount(Number(e.target.value))}
                  className="px-4 py-3 rounded-2xl border-2 border-slate-200 font-bold text-sm"
                />
              </div>

              <label className="flex items-center gap-2 text-sm font-semibold text-slate-700">
                <input type="checkbox" checked={genAutoPub} onChange={(e) => setGenAutoPub(e.target.checked)} />
                Tự động Publish sau khi SymPy xác thực (mặc định lưu ở Verified)
              </label>

              <QButton type="submit" fullWidth variant="emerald">
                Chạy SymPy Generator ({genCount} câu)
              </QButton>
            </form>

            <form onSubmit={runAiAdvanced} className="q-card p-6 space-y-4">
              <h2 className="font-display font-black text-xl text-slate-900 flex items-center gap-2">
                <Sparkles className="w-5 h-5 text-[#166534]" /> Tầng 3: AI Advanced Draft Generator
              </h2>
              <p className="text-xs text-slate-600">
                Sinh nháp bài toán tư duy mới lạ (Kangaroo / TIMO / Vào Lớp 6), chạy SymPy kiểm chứng nghiệm đẹp và luôn lưu ở trạng thái <strong>Draft</strong> chờ Admin duyệt.
              </p>
              <select
                value={aiLessonId}
                onChange={(e) => setAiLessonId(e.target.value)}
                className="w-full px-4 py-3 rounded-2xl border-2 border-slate-200 bg-white font-bold text-sm"
              >
                {lessonsFlat.map((l) => (
                  <option key={l.id} value={l.id}>
                    {l.title}
                  </option>
                ))}
              </select>
              <select
                value={aiStyle}
                onChange={(e) => setAiStyle(e.target.value)}
                className="w-full px-4 py-3 rounded-2xl border-2 border-slate-200 bg-white font-bold text-sm"
              >
                <option value="kangaroo">Phong cách Kangaroo</option>
                <option value="timo">Phong cách TIMO / SASMO</option>
                <option value="vao_lop_6">Ôn thi vào Lớp 6 chất lượng cao</option>
                <option value="reverse_problem">Nâng cấp đảo ngược dữ kiện</option>
              </select>
              <input
                value={aiHint}
                onChange={(e) => setAiHint(e.target.value)}
                placeholder="Gợi ý chủ đề kết hợp..."
                className="w-full px-4 py-3 rounded-2xl border-2 border-slate-200 text-sm"
              />
              <QButton type="submit" fullWidth variant="violet">
                Sinh nháp Nâng cao (Draft + SymPy Check)
              </QButton>
            </form>
          </div>
        )}

        {/* TAB: QUESTION REPORTS */}
        {tab === "overview" && (
          <section className="q-card p-6 space-y-3">
            <h2 className="font-display font-black text-xl text-slate-900">Báo lỗi câu hỏi từ Học sinh / Phụ huynh</h2>
            {reports.length === 0 ? (
              <p className="text-sm text-slate-500">Chưa có báo lỗi nào — tuyệt vời!</p>
            ) : (
              reports.map((r) => (
                <div key={r.id} className="p-4 rounded-2xl bg-slate-50 border border-slate-200 flex flex-wrap justify-between items-center gap-3">
                  <div>
                    <div className="font-bold text-sm text-slate-900">{r.reason} — {r.question_preview}</div>
                    <div className="text-xs text-slate-500">Người báo: {r.reporter_name} • {r.description}</div>
                  </div>
                  {r.status === "open" ? (
                    <QButton
                      size="sm"
                      variant="emerald"
                      onClick={async () => {
                        await apiFetch(`/admin/reports/${r.id}`, {
                          method: "PATCH",
                          body: JSON.stringify({ status: "resolved" }),
                        });
                        loadAll(statusFilter);
                      }}
                    >
                      Đánh dấu Đã xử lý
                    </QButton>
                  ) : (
                    <span className="text-xs font-black uppercase text-emerald-700">{r.status}</span>
                  )}
                </div>
              ))
            )}
          </section>
        )}

        {/* TAB: USERS & AUDIT LOGS */}
        {tab === "users" && (
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <section className="q-card p-6 space-y-3">
              <h2 className="font-display font-black text-lg text-slate-900">Tài khoản hệ thống ({users.length})</h2>
              <div className="divide-y divide-slate-100">
                {users.map((u) => (
                  <div key={u.id} className="py-3 flex items-center justify-between gap-2 text-sm">
                    <div>
                      <div className="font-bold text-slate-900">
                        {u.full_name}{" "}
                        <span
                          className={`text-[11px] font-bold uppercase px-2 py-0.5 rounded-full ml-1 ${
                            u.role === "parent"
                              ? "bg-[#FEF9C3] text-[#854D0E] border border-[#FACC15]"
                              : "bg-[#EBF9EF] text-[#15803D]"
                          }`}
                        >
                          {u.role === "parent" ? "Phụ huynh" : u.role === "student" ? "Học sinh" : "Quản trị"}
                        </span>
                      </div>
                      <div className="text-xs text-slate-500">{u.username || u.email}</div>
                    </div>
                    <span className={`text-xs font-extrabold ${u.is_active ? "text-[#16A34A]" : "text-[#166534]"}`}>
                      {u.is_active ? "Hoạt động" : "Tạm khóa"}
                    </span>
                  </div>
                ))}
              </div>
            </section>

            <section className="q-card p-6 space-y-3">
              <h2 className="font-display font-black text-lg text-slate-900 flex items-center gap-1.5">
                <History className="w-5 h-5 text-[#16A34A]" /> Audit Logs (Nhật ký quản trị)
              </h2>
              <div className="space-y-2 max-h-[480px] overflow-y-auto">
                {auditLogs.length === 0 ? (
                  <p className="text-sm text-slate-500">Chưa có bản ghi kiểm toán nào.</p>
                ) : (
                  auditLogs.map((l) => (
                    <div key={l.id} className="p-3 rounded-2xl bg-slate-50 border border-slate-200 text-xs">
                      <div className="font-black text-slate-800">
                        {l.actor_name} → <span className="text-[#15803D]">{l.action}</span> ({l.entity_type})
                      </div>
                      <div className="text-slate-500 mt-0.5 font-mono truncate">{JSON.stringify(l.details)}</div>
                    </div>
                  ))
                )}
              </div>
            </section>
          </div>
        )}
      </div>
    </AppShell>
  );
}
