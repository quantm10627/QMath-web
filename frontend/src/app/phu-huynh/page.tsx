"use client";

import React, { useEffect, useState } from "react";
import {
  BookOpen,
  Check,
  ClipboardList,
  Flame,
  Gift,
  Link2,
  MessageSquareText,
  Plus,
  Star,
  Trash2,
  UserPlus,
  X,
} from "lucide-react";
import { AppShell } from "@/components/layout/AppShell";
import { MathText } from "@/components/ui/MathText";
import { QButton } from "@/components/ui/QButton";
import { apiFetch } from "@/lib/api";

export default function ParentPortalPage() {
  const [tab, setTab] = useState<"overview" | "assignments" | "ai" | "rewards" | "children">("overview");
  const [children, setChildren] = useState<any[]>([]);
  const [selectedChildId, setSelectedChildId] = useState<string>("");
  const [dashboard, setDashboard] = useState<any>(null);
  const [aiLogs, setAiLogs] = useState<any[]>([]);
  const [assignments, setAssignments] = useState<any[]>([]);
  const [rewards, setRewards] = useState<any[]>([]);
  const [redemptions, setRedemptions] = useState<any[]>([]);
  const [lessonsFlat, setLessonsFlat] = useState<any[]>([]);
  const [examTemplates, setExamTemplates] = useState<any[]>([]);
  const [notice, setNotice] = useState<string | null>(null);
  const [err, setErr] = useState<string | null>(null);

  // Forms state
  const [newReward, setNewReward] = useState({ title: "", description: "", star_cost: 120 });
  const [newAssign, setNewAssign] = useState({
    assignment_type: "lesson",
    target_id: "",
    title: "",
    note: "",
    reward_bonus_stars: 25,
  });
  const [inviteCode, setInviteCode] = useState("");
  const [newChild, setNewChild] = useState({ full_name: "", username: "", password: "", preferred_textbook: "KNTT" });

  const loadBase = async () => {
    const [ch, rw, red, mp, ex] = await Promise.all([
      apiFetch("/parent/children"),
      apiFetch("/parent/rewards"),
      apiFetch("/parent/redemptions"),
      apiFetch("/learn/grade-5/map"),
      apiFetch("/exams/templates"),
    ]);
    setChildren(ch);
    setRewards(rw);
    setRedemptions(red);
    const flat = (mp?.topics || []).flatMap((t: any) =>
      (t.lessons || []).map((l: any) => ({ id: l.id, title: `${t.code} - ${l.title}` }))
    );
    setLessonsFlat(flat);
    setExamTemplates(ex || []);
    if (ch.length > 0 && !selectedChildId) {
      setSelectedChildId(ch[0].student_id);
    }
  };

  const loadChildDetails = async (studentId: string) => {
    if (!studentId) return;
    const [dash, logs, assigns] = await Promise.all([
      apiFetch(`/parent/children/${studentId}/dashboard`),
      apiFetch(`/parent/children/${studentId}/ai-logs`),
      apiFetch(`/parent/assignments?student_id=${studentId}`),
    ]);
    setDashboard(dash);
    setAiLogs(logs);
    setAssignments(assigns);
  };

  useEffect(() => {
    loadBase().catch(() => {});
  }, []);

  useEffect(() => {
    if (selectedChildId) {
      loadChildDetails(selectedChildId).catch(() => {});
    }
  }, [selectedChildId]);

  const flash = (m: string) => {
    setErr(null);
    setNotice(m);
  };

  const handleResolveRedemption = async (id: string, decision: "approve" | "reject") => {
    const res = await apiFetch(`/parent/redemptions/${id}/resolve`, {
      method: "POST",
      body: JSON.stringify({
        decision,
        parent_note: decision === "approve" ? "Ba/Mẹ tự hào về con lắm!" : "Để cuối tuần đổi nhé con, mẹ hoàn lại Sao!",
      }),
    });
    flash(res.message);
    await Promise.all([loadBase(), loadChildDetails(selectedChildId)]);
  };

  const handleCreateReward = async (e: React.FormEvent) => {
    e.preventDefault();
    await apiFetch("/parent/rewards", {
      method: "POST",
      body: JSON.stringify({
        student_id: selectedChildId || null,
        title: newReward.title,
        description: newReward.description,
        star_cost: Number(newReward.star_cost),
      }),
    });
    setNewReward({ title: "", description: "", star_cost: 120 });
    flash("Đã thêm phần quà thực tế mới cho con!");
    loadBase();
  };

  const handleCreateAssignment = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedChildId || !newAssign.target_id) return;
    await apiFetch("/parent/assignments", {
      method: "POST",
      body: JSON.stringify({
        student_id: selectedChildId,
        assignment_type: newAssign.assignment_type,
        target_lesson_id: newAssign.assignment_type === "lesson" ? Number(newAssign.target_id) : null,
        target_exam_template_id: newAssign.assignment_type === "exam_template" ? Number(newAssign.target_id) : null,
        title: newAssign.title || "Bài luyện tập Ba/Mẹ giao",
        note: newAssign.note,
        reward_bonus_stars: Number(newAssign.reward_bonus_stars),
      }),
    });
    setNewAssign({ assignment_type: "lesson", target_id: "", title: "", note: "", reward_bonus_stars: 25 });
    flash("Đã giao bài thành công! Bé sẽ thấy huy hiệu 'Ba/Mẹ giao' trên bản đồ.");
    loadChildDetails(selectedChildId);
  };

  const handleLinkByCode = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      const res = await apiFetch("/parent/children/link", {
        method: "POST",
        body: JSON.stringify({ invite_code: inviteCode }),
      });
      setInviteCode("");
      flash(res.message);
      loadBase();
    } catch (e: any) {
      setErr(e?.message || "Mã mời không hợp lệ.");
    }
  };

  const handleCreateChild = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      const res = await apiFetch("/parent/children/create", {
        method: "POST",
        body: JSON.stringify(newChild),
      });
      setNewChild({ full_name: "", username: "", password: "", preferred_textbook: "KNTT" });
      flash(res.message);
      await loadBase();
      setSelectedChildId(res.student_id);
    } catch (e: any) {
      setErr(e?.message || "Không thể tạo tài khoản con.");
    }
  };

  const pendingRedemptions = redemptions.filter((r) => r.status === "pending");

  return (
    <AppShell requiredRole="parent">
      <div className="space-y-6">
        {/* Top Bar with Child Selector */}
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div>
            <h1 className="font-display font-black text-3xl text-slate-900">
              Cổng Phụ Huynh — Đồng Hành Cùng Con
            </h1>
            <p className="text-sm text-slate-600 mt-0.5">
              Theo dõi tiến độ Toán Lớp 5, đọc nhật ký AI Gia sư, giao bài và duyệt Đổi Quà Thực Tế.
            </p>
          </div>

          <div className="flex items-center gap-2.5">
            {children.length > 0 && (
              <select
                value={selectedChildId}
                onChange={(e) => setSelectedChildId(e.target.value)}
                className="px-4 py-2.5 rounded-2xl border-2 border-emerald-300 bg-white font-display font-extrabold text-sm text-slate-800"
              >
                {children.map((c) => (
                  <option key={c.student_id} value={c.student_id}>
                    {c.full_name} ({c.username})
                  </option>
                ))}
              </select>
            )}
            <QButton size="sm" variant="sky" onClick={() => setTab("children")}>
              <UserPlus className="w-4 h-4" /> Thêm / Liên kết con
            </QButton>
          </div>
        </div>

        {/* Navigation Tabs */}
        <div className="flex flex-wrap gap-2 bg-white p-1.5 rounded-2xl border-2 border-slate-200">
          {[
            { id: "overview", label: "Tổng quan & Báo cáo", icon: BookOpen },
            { id: "assignments", label: "Giao bài tập", icon: ClipboardList },
            { id: "ai", label: "Nhật ký AI của con", icon: MessageSquareText },
            {
              id: "rewards",
              label: `Quà Thực Tế (${pendingRedemptions.length} chờ duyệt)`,
              icon: Gift,
            },
            { id: "children", label: "Tài khoản Con & Mã mời", icon: Link2 },
          ].map((t) => {
            const Icon = t.icon;
            return (
              <button
                key={t.id}
                onClick={() => setTab(t.id as any)}
                className={`px-3.5 py-2 rounded-xl font-display font-extrabold text-xs sm:text-sm flex items-center gap-1.5 transition-all ${
                  tab === t.id ? "bg-emerald-500 text-white" : "text-slate-600 hover:bg-slate-100"
                }`}
              >
                <Icon className="w-4 h-4" /> {t.label}
              </button>
            );
          })}
        </div>

        {notice && <div className="p-4 rounded-2xl bg-emerald-50 border-2 border-emerald-300 text-emerald-900 font-bold text-sm">{notice}</div>}
        {err && <div className="p-4 rounded-2xl bg-[#EBF9EF] border-2 border-[#86EFAC] text-[#14532D] font-bold text-sm">{err}</div>}

        {/* TAB 1: OVERVIEW */}
        {tab === "overview" && dashboard && (
          <div className="space-y-6">
            <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
              <div className="q-card p-5">
                <div className="text-xs font-bold text-slate-500">Chuỗi Streak</div>
                <div className="font-bold text-3xl text-[#15803D] flex items-center gap-1.5 mt-1">
                  <Flame className="w-7 h-7 text-[#15803D] fill-[#16A34A]" /> {dashboard.student.current_streak} ngày
                </div>
              </div>
              <div className="q-card p-5">
                <div className="text-xs font-bold text-slate-500">Tiến độ Lớp 5</div>
                <div className="font-display font-black text-3xl text-emerald-600 mt-1">
                  {dashboard.kpi.completed_lessons}/{dashboard.kpi.total_lessons} <span className="text-sm">bài</span>
                </div>
              </div>
              <div className="q-card p-5">
                <div className="text-xs font-bold text-slate-500">Điểm TB kiểm tra</div>
                <div className="font-bold text-3xl text-[#15803D] mt-1">
                  {dashboard.kpi.avg_exam_score !== null ? `${dashboard.kpi.avg_exam_score}/10` : "Chưa thi"}
                </div>
              </div>
              <div className="q-card p-5">
                <div className="text-xs font-bold text-slate-500">Số dư Sao Vàng</div>
                <div className="font-display font-black text-3xl text-[#15803D] flex items-center gap-1 mt-1">
                  <Star className="w-7 h-7 fill-[#16A34A]" /> {dashboard.student.star_balance}
                </div>
              </div>
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              {/* Topic Strengths & Weaknesses */}
              <section className="q-card p-6 space-y-4">
                <h2 className="font-display font-black text-lg text-slate-900">
                  Biểu đồ Điểm Mạnh & Mạch Kiến Thức Cần Ôn
                </h2>
                <div className="space-y-3">
                  {(dashboard.topic_mastery || []).map((tm: any) => (
                    <div key={tm.topic_id} className="space-y-1">
                      <div className="flex justify-between text-xs font-bold">
                        <span className="text-slate-800 truncate pr-2">{tm.title}</span>
                        <span
                          className={
                            tm.accuracy_pct === null
                              ? "text-slate-400"
                              : tm.accuracy_pct >= 85
                              ? "text-emerald-600"
                              : tm.accuracy_pct >= 70
                              ? "text-[#16A34A]"
                              : "text-[#15803D]"
                          }
                        >
                          {tm.accuracy_pct !== null ? `${tm.accuracy_pct}% (${tm.status_label})` : "Chưa luyện"}
                        </span>
                      </div>
                      <div className="h-2.5 rounded-full bg-slate-100 overflow-hidden">
                        <div
                          className="h-full rounded-full"
                          style={{
                            width: `${tm.accuracy_pct || 0}%`,
                            backgroundColor: tm.color_hex,
                          }}
                        />
                      </div>
                    </div>
                  ))}
                </div>
              </section>

              {/* Pending Redemptions & Recent Exams */}
              <div className="space-y-5">
                <section
                  className={`q-card p-6 space-y-3 ${
                    pendingRedemptions.length > 0
                      ? "border-[#FACC15] bg-[#FEF9C3]/35"
                      : "border-[#BCE5C9] bg-[#EBF9EF]/30"
                  }`}
                >
                  <h2 className="font-bold text-lg text-[#14261C] flex items-center gap-2">
                    Yêu cầu đổi quà chờ duyệt
                    {pendingRedemptions.length > 0 && (
                      <span className="text-xs font-bold px-2.5 py-0.5 rounded-full bg-[#FEF9C3] text-[#854D0E] border border-[#FACC15]">
                        {pendingRedemptions.length} chờ xử lý
                      </span>
                    )}
                  </h2>
                  {pendingRedemptions.length === 0 ? (
                    <p className="text-sm text-slate-500">Hiện chưa có yêu cầu đổi quà nào đang chờ.</p>
                  ) : (
                    pendingRedemptions.map((r) => (
                      <div key={r.id} className="p-3.5 rounded-2xl bg-white border border-[#BCE5C9] space-y-2.5">
                        <div className="flex justify-between items-start gap-2">
                          <div>
                            <div className="font-bold text-slate-900">
                              {r.student_name} muốn đổi &ldquo;{r.reward_title}&rdquo;
                            </div>
                            <div className="text-xs text-[#15803D] font-bold">{r.stars_spent} Sao Vàng</div>
                          </div>
                        </div>
                        <div className="flex gap-2">
                          <QButton size="sm" variant="emerald" onClick={() => handleResolveRedemption(r.id, "approve")}>
                            <Check className="w-4 h-4" /> Xác nhận trao quà
                          </QButton>
                          <QButton size="sm" variant="ghost" onClick={() => handleResolveRedemption(r.id, "reject")}>
                            <X className="w-4 h-4" /> Từ chối (Hoàn Sao)
                          </QButton>
                        </div>
                      </div>
                    ))
                  )}
                </section>

                <section className="q-card p-6 space-y-3">
                  <h2 className="font-display font-black text-lg text-slate-900">Bài kiểm tra gần nhất</h2>
                  {(dashboard.recent_exams || []).length === 0 ? (
                    <p className="text-sm text-slate-500">Con chưa làm bài kiểm tra tính giờ nào.</p>
                  ) : (
                    dashboard.recent_exams.map((ex: any) => (
                      <div key={ex.session_id} className="p-3 rounded-2xl bg-slate-50 border border-slate-200 flex justify-between items-center gap-3">
                        <div>
                          <div className="flex flex-wrap items-center gap-2">
                            <span
                              className={`px-2 py-0.5 rounded-full text-[11px] font-semibold ${
                                ex.tier === "60m"
                                  ? "bg-[#14261C] text-white"
                                  : ex.tier === "30m"
                                  ? "bg-[#166534] text-white"
                                  : "bg-[#22C55E] text-white"
                              }`}
                            >
                              {ex.tier === "60m" ? "45–60 phút" : ex.tier === "30m" ? "30 phút" : "15 phút"}
                            </span>
                            <span className="font-bold text-sm text-slate-900">{ex.title}</span>
                          </div>
                          <div className="text-xs text-slate-500 mt-0.5">Đúng {ex.correct_count}/{ex.total_questions} câu</div>
                        </div>
                        <span className="font-display font-black text-lg text-emerald-700">{ex.score}/10</span>
                      </div>
                    ))
                  )}
                </section>
              </div>
            </div>
          </div>
        )}

        {/* TAB 2: ASSIGNMENTS */}
        {tab === "assignments" && (
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <form onSubmit={handleCreateAssignment} className="q-card p-6 space-y-4">
              <h2 className="font-display font-black text-xl text-slate-900">Giao bài học / Đề kiểm tra mới</h2>
              <div className="grid grid-cols-2 gap-2">
                {[
                  { id: "lesson", label: "Bài học Bản đồ" },
                  { id: "exam_template", label: "Đề kiểm tra 15/30/60p" },
                ].map((opt) => (
                  <button
                    key={opt.id}
                    type="button"
                    onClick={() => setNewAssign((p) => ({ ...p, assignment_type: opt.id, target_id: "" }))}
                    className={`py-2.5 rounded-xl font-bold text-sm border-2 ${
                      newAssign.assignment_type === opt.id
                        ? "bg-[#EBF9EF] border-[#16A34A] text-[#15803D]"
                        : "bg-white border-slate-200 text-slate-600"
                    }`}
                  >
                    {opt.label}
                  </button>
                ))}
              </div>

              <select
                required
                value={newAssign.target_id}
                onChange={(e) => {
                  const id = e.target.value;
                  const found =
                    newAssign.assignment_type === "lesson"
                      ? lessonsFlat.find((l) => String(l.id) === id)
                      : examTemplates.find((ex) => String(ex.id) === id);
                  setNewAssign((p) => ({ ...p, target_id: id, title: found?.title || p.title }));
                }}
                className="w-full px-4 py-3 rounded-2xl border-2 border-slate-200 bg-white text-sm font-semibold"
              >
                <option value="">-- Chọn mục tiêu giao cho con --</option>
                {(newAssign.assignment_type === "lesson" ? lessonsFlat : examTemplates).map((item: any) => (
                  <option key={item.id} value={item.id}>
                    {item.title}
                  </option>
                ))}
              </select>

              <input
                required
                value={newAssign.title}
                onChange={(e) => setNewAssign((p) => ({ ...p, title: e.target.value }))}
                placeholder="Tiêu đề mục tiêu..."
                className="w-full px-4 py-3 rounded-2xl border-2 border-slate-200 text-sm"
              />

              <div className="grid grid-cols-2 gap-3">
                <input
                  value={newAssign.note}
                  onChange={(e) => setNewAssign((p) => ({ ...p, note: e.target.value }))}
                  placeholder="Lời nhắn khích lệ con..."
                  className="px-4 py-3 rounded-2xl border-2 border-slate-200 text-sm"
                />
                <input
                  type="number"
                  min={0}
                  max={200}
                  value={newAssign.reward_bonus_stars}
                  onChange={(e) => setNewAssign((p) => ({ ...p, reward_bonus_stars: Number(e.target.value) }))}
                  className="px-4 py-3 rounded-2xl border-2 border-slate-200 text-sm font-bold"
                  title="Sao thưởng thêm"
                />
              </div>

              <QButton type="submit" fullWidth variant="emerald">
                <Plus className="w-4 h-4" /> Giao bài cho con (+{newAssign.reward_bonus_stars} Sao thưởng)
              </QButton>
            </form>

            <section className="q-card p-6 space-y-3">
              <h2 className="font-display font-black text-xl text-slate-900">Danh sách bài đã giao</h2>
              {assignments.length === 0 ? (
                <p className="text-sm text-slate-500">Chưa giao bài nào cho bé.</p>
              ) : (
                assignments.map((a) => (
                  <div key={a.id} className="p-4 rounded-2xl bg-slate-50 border border-slate-200 flex items-center justify-between gap-3">
                    <div>
                      <div className="font-bold text-slate-900 text-sm">{a.title}</div>
                      <div className="text-xs text-slate-500">
                        Thưởng thêm +{a.reward_bonus_stars} Sao • Trạng thái:{" "}
                        <strong className={a.status === "completed" ? "text-emerald-600" : "text-[#15803D]"}>
                          {a.status === "completed" ? "Đã hoàn thành ✓" : "Đang chờ bé làm"}
                        </strong>
                      </div>
                    </div>
                    <button
                      onClick={async () => {
                        await apiFetch(`/parent/assignments/${a.id}`, { method: "DELETE" });
                        loadChildDetails(selectedChildId);
                      }}
                      className="p-2 text-slate-400 hover:text-[#15803D]"
                      aria-label="Xóa bài giao"
                    >
                      <Trash2 className="w-4 h-4" />
                    </button>
                  </div>
                ))
              )}
            </section>
          </div>
        )}

        {/* TAB 3: AI CHAT LOGS */}
        {tab === "ai" && (
          <section className="space-y-4">
            <h2 className="font-bold text-xl text-[#18221D]">
              Nhật ký con trò chuyện cùng Gia sư Gấu Trúc Pipo
            </h2>
            {aiLogs.length === 0 ? (
              <div className="q-card p-8 text-center text-slate-500">Con chưa có hội thoại nào với AI Gia sư.</div>
            ) : (
              aiLogs.map((sess) => (
                <div key={sess.session_id} className="q-card p-5 space-y-3">
                  <div className="flex flex-wrap justify-between gap-2 pb-2 border-b border-slate-100">
                    <div className="font-bold text-sm text-slate-900">
                      Bài toán: <MathText text={sess.question_prompt} />
                    </div>
                    <span className="text-xs font-semibold px-2.5 py-1 rounded-full bg-[#EBF9EF] text-[#15803D] border border-[#BCE5C9]">
                      Mức gợi ý: Bước {sess.current_socratic_tier}/3
                    </span>
                  </div>
                  <div className="space-y-2">
                    {(sess.messages || []).map((m: any) => (
                      <div
                        key={m.id}
                        className={`p-3 rounded-2xl text-sm ${
                          m.sender === "student" ? "bg-emerald-50 border border-emerald-200" : "bg-slate-50 border border-slate-200"
                        }`}
                      >
                        <div className="text-[11px] font-black uppercase text-slate-500 mb-1">
                          {m.sender === "student" ? "Bé hỏi" : `Gia sư Pipo (Gợi ý bước ${m.socratic_tier || 1})`}
                        </div>
                        <MathText text={m.content} />
                      </div>
                    ))}
                  </div>
                </div>
              ))
            )}
          </section>
        )}

        {/* TAB 4: PARENT REAL-WORLD REWARDS */}
        {tab === "rewards" && (
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <form onSubmit={handleCreateReward} className="q-card p-6 space-y-4">
              <h2 className="font-display font-black text-xl text-slate-900">Tạo Phần Quà Thực Tế mới</h2>
              <p className="text-xs text-slate-500">
                Biến Sao Vàng thành phần thưởng đời thật để tạo động lực học tự giác cực mạnh cho bé!
              </p>
              <input
                required
                value={newReward.title}
                onChange={(e) => setNewReward((p) => ({ ...p, title: e.target.value }))}
                placeholder="VD: 1 Ly kem tươi / 30 phút xem hoạt hình / 1 cuốn truyện"
                className="w-full px-4 py-3 rounded-2xl border-2 border-slate-200 text-sm"
              />
              <input
                value={newReward.description}
                onChange={(e) => setNewReward((p) => ({ ...p, description: e.target.value }))}
                placeholder="Mô tả ngắn..."
                className="w-full px-4 py-3 rounded-2xl border-2 border-slate-200 text-sm"
              />
              <div>
                <label className="block text-xs font-bold text-slate-600 mb-1">Số Sao Vàng cần để đổi:</label>
                <input
                  type="number"
                  min={10}
                  required
                  value={newReward.star_cost}
                  onChange={(e) => setNewReward((p) => ({ ...p, star_cost: Number(e.target.value) }))}
                  className="w-full px-4 py-3 rounded-2xl border-2 border-[#86EFAC] font-display font-black text-lg"
                />
              </div>
              <QButton type="submit" fullWidth variant="gold">
                <Plus className="w-4 h-4" /> Thêm vào Cửa hàng Quà của Con
              </QButton>
            </form>

            <div className="space-y-5">
              <section className="q-card p-6 space-y-3">
                <h2 className="font-display font-black text-lg text-slate-900">Danh mục quà hiện có</h2>
                {rewards.map((r) => (
                  <div key={r.id} className="p-3.5 rounded-2xl bg-slate-50 border border-slate-200 flex items-center justify-between gap-3">
                    <div>
                      <div className="font-bold text-slate-900">{r.title}</div>
                      <div className="text-xs font-extrabold text-[#15803D]">⭐ {r.star_cost} Sao Vàng</div>
                    </div>
                    <button
                      onClick={async () => {
                        await apiFetch(`/parent/rewards/${r.id}`, { method: "DELETE" });
                        loadBase();
                      }}
                      className="p-2 text-slate-400 hover:text-[#15803D]"
                    >
                      <Trash2 className="w-4 h-4" />
                    </button>
                  </div>
                ))}
              </section>

              <section className="q-card p-6 space-y-3">
                <h2 className="font-display font-black text-lg text-slate-900">Tất cả yêu cầu đổi quà</h2>
                {redemptions.map((r) => (
                  <div key={r.id} className="p-3.5 rounded-2xl bg-slate-50 border border-slate-200 space-y-2">
                    <div className="flex justify-between items-center">
                      <span className="font-bold text-sm">
                        {r.student_name}: {r.reward_title} ({r.stars_spent} ⭐)
                      </span>
                      <span className="text-xs font-black uppercase px-2.5 py-0.5 rounded-full bg-white border">
                        {r.status}
                      </span>
                    </div>
                    {r.status === "pending" && (
                      <div className="flex gap-2">
                        <QButton size="sm" variant="emerald" onClick={() => handleResolveRedemption(r.id, "approve")}>
                          Duyệt trao quà
                        </QButton>
                        <QButton size="sm" variant="ghost" onClick={() => handleResolveRedemption(r.id, "reject")}>
                          Từ chối & Hoàn Sao
                        </QButton>
                      </div>
                    )}
                  </div>
                ))}
              </section>
            </div>
          </div>
        )}

        {/* TAB 5: CREATE OR LINK CHILD */}
        {tab === "children" && (
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <form onSubmit={handleCreateChild} className="q-card p-6 space-y-4">
              <h2 className="font-display font-black text-xl text-slate-900">
                Cách A: Tạo tài khoản mới cho con (Tự liên kết)
              </h2>
              <input
                required
                value={newChild.full_name}
                onChange={(e) => setNewChild((p) => ({ ...p, full_name: e.target.value }))}
                placeholder="Họ tên của bé (VD: Bé An)"
                className="w-full px-4 py-3 rounded-2xl border-2 border-slate-200 text-sm"
              />
              <input
                required
                value={newChild.username}
                onChange={(e) => setNewChild((p) => ({ ...p, username: e.target.value }))}
                placeholder="Tên đăng nhập của bé (VD: be_an_5b)"
                className="w-full px-4 py-3 rounded-2xl border-2 border-slate-200 text-sm"
              />
              <input
                type="password"
                required
                minLength={4}
                value={newChild.password}
                onChange={(e) => setNewChild((p) => ({ ...p, password: e.target.value }))}
                placeholder="Mật khẩu dễ nhớ cho bé (từ 4 ký tự)"
                className="w-full px-4 py-3 rounded-2xl border-2 border-slate-200 text-sm"
              />
              <select
                value={newChild.preferred_textbook}
                onChange={(e) => setNewChild((p) => ({ ...p, preferred_textbook: e.target.value }))}
                className="w-full px-4 py-3 rounded-2xl border-2 border-slate-200 bg-white text-sm font-semibold"
              >
                <option value="KNTT">SGK: Kết nối tri thức</option>
                <option value="CTST">SGK: Chân trời sáng tạo</option>
                <option value="CD">SGK: Cánh Diều</option>
              </select>
              <QButton type="submit" fullWidth variant="emerald">
                Tạo & Liên kết tài khoản con
              </QButton>
            </form>

            <form onSubmit={handleLinkByCode} className="q-card p-6 space-y-4">
              <h2 className="font-display font-black text-xl text-slate-900">
                Cách B: Nhập Mã mời 6 ký tự từ tài khoản con
              </h2>
              <p className="text-sm text-slate-600">
                Nếu bé đã có tài khoản QMath, hãy mở trang <strong>Hồ sơ</strong> của bé để lấy mã mời 6 ký tự (VD: <code>QM7K9P</code>).
              </p>
              <input
                required
                value={inviteCode}
                onChange={(e) => setInviteCode(e.target.value.toUpperCase())}
                placeholder="Nhập mã mời 6 ký tự..."
                className="w-full px-4 py-3.5 rounded-2xl border-2 border-[#16A34A] text-center font-bold text-2xl tracking-widest uppercase"
              />
              <QButton type="submit" fullWidth variant="sky">
                <Link2 className="w-4 h-4" /> Kết nối tài khoản con ngay
              </QButton>
            </form>
          </div>
        )}
      </div>
    </AppShell>
  );
}
