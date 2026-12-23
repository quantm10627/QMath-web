"use client";

import React, { useEffect, useState } from "react";
import { Check, Gift, ShoppingBag, Sparkles, Star } from "lucide-react";
import { AppShell } from "@/components/layout/AppShell";
import { MascotPanda } from "@/components/ui/MascotPanda";
import { QButton } from "@/components/ui/QButton";
import { apiFetch, getCachedApi } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";

export default function RewardsShopPage() {
  const { user, refreshUser } = useAuth();
  const [tab, setTab] = useState<"mascot" | "realworld">("mascot");
  const [shop, setShop] = useState<any>(() => getCachedApi("/rewards/shop"));
  const [parentGifts, setParentGifts] = useState<any>(() => getCachedApi("/rewards/parent-gifts"));
  const [msg, setMsg] = useState<string | null>(null);
  const [err, setErr] = useState<string | null>(null);

  const load = async () => {
    const [s, g] = await Promise.all([apiFetch("/rewards/shop"), apiFetch("/rewards/parent-gifts")]);
    setShop(s);
    setParentGifts(g);
  };

  useEffect(() => {
    load().catch(() => {});
  }, []);

  const buyItem = async (itemId: number) => {
    setMsg(null);
    setErr(null);
    try {
      const res = await apiFetch(`/rewards/shop/${itemId}/buy`, { method: "POST" });
      setMsg(res.message);
      await Promise.all([load(), refreshUser()]);
    } catch (e: any) {
      setErr(e?.message || "Không thể mua trang bị này.");
    }
  };

  const toggleEquip = async (itemId: number) => {
    setMsg(null);
    await apiFetch(`/rewards/shop/${itemId}/equip`, { method: "POST" });
    await Promise.all([load(), refreshUser()]);
  };

  const redeemGift = async (rewardId: string) => {
    setMsg(null);
    setErr(null);
    try {
      const res = await apiFetch(`/rewards/parent-gifts/${rewardId}/redeem`, {
        method: "POST",
        body: JSON.stringify({ student_note: "Con đã chăm chỉ tích đủ Sao Vàng rồi ạ!" }),
      });
      setMsg(res.message);
      await Promise.all([load(), refreshUser()]);
    } catch (e: any) {
      setErr(e?.message || "Chưa đổi được quà.");
    }
  };

  const prof = user?.student_profile;

  return (
    <AppShell requiredRole="student">
      <div className="space-y-6">
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div>
            <h1 className="text-3xl font-bold text-[#18221D] tracking-tight">
              Cửa hàng Gấu Trúc Pipo & Đổi quà
            </h1>
            <p className="text-[#52635A] text-sm mt-1">
              Dùng Sao Vàng để sắm phụ kiện cho Gấu Trúc Pipo hoặc đổi quà thưởng từ Ba/Mẹ.
            </p>
          </div>
          <div className="px-4 py-2 rounded-2xl bg-[#EBF9EF] border border-[#BCE5C9] font-bold text-lg text-[#15803D] flex items-center gap-2">
            <Star className="w-5 h-5 fill-[#16A34A] text-[#16A34A]" />
            {prof?.star_balance ?? shop?.star_balance ?? 0} Sao Vàng
          </div>
        </div>

        <div className="flex gap-1.5 p-1 bg-white border border-[#DCE7DE] rounded-2xl max-w-lg">
          <button
            onClick={() => setTab("mascot")}
            className={`flex-1 py-2.5 px-4 rounded-xl font-semibold text-sm flex items-center justify-center gap-2 transition-colors ${
              tab === "mascot" ? "bg-[#16A34A] text-white" : "text-[#52635A] hover:bg-[#F2F7F3]"
            }`}
          >
            <ShoppingBag className="w-4 h-4" /> Trang bị cho Pipo
          </button>
          <button
            onClick={() => setTab("realworld")}
            className={`flex-1 py-2.5 px-4 rounded-xl font-semibold text-sm flex items-center justify-center gap-2 transition-colors ${
              tab === "realworld" ? "bg-[#16A34A] text-white" : "text-[#52635A] hover:bg-[#F2F7F3]"
            }`}
          >
            <Gift className="w-4 h-4" /> Quà từ Ba/Mẹ
          </button>
        </div>

        {msg && <div className="p-4 rounded-2xl bg-[#EBF7EE] border border-[#C6E8CE] text-[#15803D] font-medium text-sm">{msg}</div>}
        {err && <div className="p-4 rounded-2xl bg-[#EBF9EF] border border-[#86EFAC] text-[#14532D] font-medium text-sm">{err}</div>}

        {tab === "mascot" ? (
          <div className="grid grid-cols-1 lg:grid-cols-[270px_1fr] gap-6 items-start">
            <div className="q-card p-6 text-center space-y-3 lg:sticky lg:top-6">
              <div className="text-xs font-semibold text-[#16A34A] flex items-center justify-center gap-1">
                <Sparkles className="w-4 h-4" /> Gấu Trúc Pipo của con
              </div>
              <div className="flex justify-center">
                <MascotPanda
                  size={164}
                  mood="celebrate"
                  hatKey={prof?.equipped_hat_key}
                  glassesKey={prof?.equipped_glasses_key}
                  outfitKey={prof?.equipped_outfit_key}
                  frameKey={prof?.equipped_frame_key}
                  animate
                />
              </div>
              <p className="text-xs text-[#52635A]">
                Phụ kiện con chọn mặc sẽ hiển thị cùng Pipo trong góc học tập và bảng xếp hạng.
              </p>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              {(shop?.items || []).map((item: any) => (
                <div key={item.id} className="q-card p-5 flex flex-col justify-between gap-4">
                  <div className="space-y-1">
                    <div className="flex items-center justify-between gap-2">
                      <span className="text-xs font-medium px-2.5 py-0.5 rounded-full bg-[#EFF5F0] text-[#45564D]">
                        {item.slot === "hat"
                          ? "Mũ"
                          : item.slot === "glasses"
                          ? "Kính"
                          : item.slot === "outfit"
                          ? "Trang phục"
                          : "Khung ảnh"}
                      </span>
                      <span className="font-bold text-sm text-[#15803D] flex items-center gap-1">
                        <Star className="w-4 h-4 fill-[#16A34A]" /> {item.price_stars}
                      </span>
                    </div>
                    <h3 className="font-bold text-base text-[#18221D] pt-1">{item.name}</h3>
                    <p className="text-xs text-[#52635A]">{item.description}</p>
                  </div>

                  {item.owned ? (
                    <QButton
                      size="sm"
                      fullWidth
                      variant={item.equipped ? "emerald" : "ghost"}
                      onClick={() => toggleEquip(item.id)}
                    >
                      {item.equipped ? (
                        <>
                          <Check className="w-4 h-4" /> Đang mặc
                        </>
                      ) : (
                        "Mặc cho Pipo"
                      )}
                    </QButton>
                  ) : (
                    <QButton
                      size="sm"
                      fullWidth
                      variant="sky"
                      disabled={(prof?.star_balance || 0) < item.price_stars}
                      onClick={() => buyItem(item.id)}
                    >
                      Đổi {item.price_stars} Sao
                    </QButton>
                  )}
                </div>
              ))}
            </div>
          </div>
        ) : (
          <div className="space-y-6">
            {!parentGifts?.has_linked_parent ? (
              <div className="q-card p-8 text-center space-y-2">
                <h2 className="font-bold text-xl text-[#18221D]">Chưa kết nối tài khoản Ba/Mẹ</h2>
                <p className="text-sm text-[#52635A] max-w-md mx-auto">
                  Con hãy vào trang Hồ sơ để tạo mã mời 6 ký tự gửi Ba/Mẹ kết nối và thêm phần quà thưởng nhé.
                </p>
              </div>
            ) : (
              <>
                <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
                  {(parentGifts?.gifts || []).map((g: any) => (
                    <div key={g.id} className="q-card p-6 flex flex-col justify-between gap-4">
                      <div className="space-y-1.5">
                        <div className="inline-flex items-center gap-1 px-3 py-1 rounded-full bg-[#EBF9EF] border border-[#BCE5C9] text-[#15803D] font-bold text-sm">
                          <Star className="w-4 h-4 fill-[#16A34A]" /> {g.star_cost} Sao Vàng
                        </div>
                        <h3 className="font-bold text-lg text-[#18221D]">{g.title}</h3>
                        {g.description && <p className="text-sm text-[#52635A]">{g.description}</p>}
                      </div>
                      <QButton
                        fullWidth
                        variant={g.can_afford ? "gold" : "ghost"}
                        disabled={!g.can_afford}
                        onClick={() => redeemGift(g.id)}
                      >
                        {g.can_afford ? "Đổi quà ngay" : `Còn thiếu ${g.star_cost - (prof?.star_balance || 0)} Sao`}
                      </QButton>
                    </div>
                  ))}
                </div>

                <section className="q-card p-6 space-y-3">
                  <h3 className="font-bold text-base text-[#18221D]">Lịch sử yêu cầu đổi quà</h3>
                  {(parentGifts?.redemptions || []).length === 0 ? (
                    <p className="text-sm text-[#52635A]">Chưa có yêu cầu đổi quà nào.</p>
                  ) : (
                    <div className="space-y-2.5">
                      {parentGifts.redemptions.map((r: any) => (
                        <div key={r.id} className="p-3.5 rounded-2xl bg-[#F7FAF7] border border-[#E2ECE4] flex flex-wrap items-center justify-between gap-2">
                          <div>
                            <div className="font-semibold text-[#18221D] text-sm">{r.reward_title}</div>
                            <div className="text-xs text-[#52635A]">
                              {r.stars_spent} Sao {r.parent_note ? `• Lời nhắn Ba/Mẹ: "${r.parent_note}"` : ""}
                            </div>
                          </div>
                          <span
                            className={`text-xs font-semibold px-3 py-1 rounded-full ${
                              r.status === "approved"
                                ? "bg-emerald-100 text-emerald-800"
                                : r.status === "rejected"
                                ? "bg-[#F4FAF6] text-[#4B6356]"
                                : "bg-[#FEF9C3] text-[#854D0E] border border-[#FACC15]"
                            }`}
                          >
                            {r.status === "approved"
                              ? "Ba/Mẹ đã xác nhận"
                              : r.status === "rejected"
                              ? "Đã hoàn lại Sao"
                              : "Chờ Ba/Mẹ xác nhận"}
                          </span>
                        </div>
                      ))}
                    </div>
                  )}
                </section>
              </>
            )}
          </div>
        )}
      </div>
    </AppShell>
  );
}
