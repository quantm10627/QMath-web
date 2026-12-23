"use client";

import React from "react";
import { motion } from "framer-motion";

interface SvgSpec {
  kind: string;
  params: Record<string, any>;
}

const SLICE_PALETTE = ["#16A34A", "#22C55E", "#86EFAC", "#15803D", "#166534"];

/**
 * Dynamic Animated SVG Math Visual Renderer (Grade 5 GDPT 2018).
 * Strictly follows QMath palette: White + Green (~90%+) + surgical Yellow highlights.
 */
export function GeometryRenderer({ spec }: { spec?: SvgSpec | null }) {
  if (!spec || !spec.kind) return null;
  const p = spec.params || {};

  // 1. Triangle with animated altitude drop & right-angle pulse
  if (spec.kind === "triangle") {
    const verts = p.vertices || ["A", "B", "C"];
    return (
      <div className="my-4 flex justify-center">
        <svg viewBox="0 0 320 195" className="w-full max-w-[330px] bg-[#F7FBF8] rounded-2xl border border-[#DCECE1] p-2">
          <motion.polygon
            initial={{ opacity: 0, scale: 0.94 }}
            animate={{ opacity: 1, scale: 1 }}
            transition={{ duration: 0.45 }}
            points="150,25 45,155 275,155"
            fill="#DCFCE7"
            fillOpacity="0.72"
            stroke="#15803D"
            strokeWidth="2.8"
            strokeLinejoin="round"
          />
          <motion.path
            initial={{ opacity: 0, scaleY: 0 }}
            animate={{ opacity: 1, scaleY: 1 }}
            transition={{ duration: 0.55, delay: 0.15 }}
            style={{ originY: 0 }}
            d="M150 25 L150 155"
            stroke="#166534"
            strokeWidth="2.4"
            strokeDasharray="6 4"
          />
          {p.show_right_angle && (
            <polyline points="150,141 164,141 164,155" fill="none" stroke="#166534" strokeWidth="2" />
          )}
          <circle cx="150" cy="25" r="3.5" fill="#16A34A" />
          <text x="145" y="18" className="text-sm font-bold fill-[#14261C]">{verts[0]}</text>
          <text x="30" y="168" className="text-sm font-bold fill-[#14261C]">{verts[1]}</text>
          <text x="280" y="168" className="text-sm font-bold fill-[#14261C]">{verts[2]}</text>
          <text x="158" y="98" className="text-xs font-bold fill-[#15803D]">{p.height_label || "h"}</text>
          <text x="160" y="179" textAnchor="middle" className="text-xs font-bold fill-[#15803D]">{p.base_label || "a"}</text>
        </svg>
      </div>
    );
  }

  // 2. Trapezoid with animated height & base highlights
  if (spec.kind === "trapezoid") {
    return (
      <div className="my-4 flex justify-center">
        <svg viewBox="0 0 320 195" className="w-full max-w-[330px] bg-[#F7FBF8] rounded-2xl border border-[#DCECE1] p-2">
          <motion.polygon
            initial={{ opacity: 0, scale: 0.94 }}
            animate={{ opacity: 1, scale: 1 }}
            transition={{ duration: 0.45 }}
            points="95,35 225,35 280,150 40,150"
            fill="#EBF9EF"
            fillOpacity="0.82"
            stroke="#15803D"
            strokeWidth="2.8"
            strokeLinejoin="round"
          />
          <motion.path
            initial={{ opacity: 0, scaleY: 0 }}
            animate={{ opacity: 1, scaleY: 1 }}
            transition={{ duration: 0.55, delay: 0.15 }}
            style={{ originY: 0 }}
            d="M95 35 L95 150"
            stroke="#166534"
            strokeWidth="2.4"
            strokeDasharray="6 4"
          />
          <polyline points="95,138 107,138 107,150" fill="none" stroke="#166534" strokeWidth="2" />
          <text x="160" y="24" textAnchor="middle" className="text-xs font-bold fill-[#14261C]">{p.top_label}</text>
          <text x="160" y="174" textAnchor="middle" className="text-xs font-bold fill-[#14261C]">{p.bottom_label}</text>
          <text x="103" y="98" className="text-xs font-bold fill-[#15803D]">{p.height_label}</text>
        </svg>
      </div>
    );
  }

  // 3. Circle with subtle animated radius sweep
  if (spec.kind === "circle") {
    const shaded = Boolean(p.shaded);
    return (
      <div className="my-4 flex justify-center">
        <svg viewBox="0 0 260 198" className="w-full max-w-[270px] bg-[#F7FBF8] rounded-2xl border border-[#DCECE1] p-2">
          {shaded && (
            <rect x="65" y="25" width="130" height="130" fill="#BCE5C9" fillOpacity="0.45" stroke="#15803D" strokeWidth="2.8" />
          )}
          <circle
            cx="130"
            cy="90"
            r="65"
            fill={shaded ? "#FFFFFF" : "#DCFCE7"}
            fillOpacity={shaded ? "1" : "0.78"}
            stroke="#16A34A"
            strokeWidth="2.8"
          />
          <g>
            <animateTransform
              attributeName="transform"
              type="rotate"
              values="0 130 90; -14 130 90; 0 130 90"
              dur="4.6s"
              repeatCount="indefinite"
            />
            <line x1="130" y1="90" x2="195" y2="90" stroke="#166534" strokeWidth="2.6" strokeLinecap="round" />
            <circle cx="195" cy="90" r="3.5" fill="#16A34A" />
          </g>
          <circle cx="130" cy="90" r="4" fill="#14261C" />
          <text x="130" y="180" textAnchor="middle" className="text-xs font-bold fill-[#14261C]">{p.radius_label}</text>
        </svg>
      </div>
    );
  }

  // 4. Pie Chart
  if (spec.kind === "pie_chart") {
    const slices: Array<{ label: string; percent: number; color?: string }> = p.slices || [];
    let cumulative = 0;
    const radius = 58;
    const cx = 85;
    const cy = 85;

    const paths = slices.map((s, idx) => {
      const col = SLICE_PALETTE[idx % SLICE_PALETTE.length];
      const startAngle = (cumulative / 100) * Math.PI * 2 - Math.PI / 2;
      cumulative += s.percent;
      const endAngle = (cumulative / 100) * Math.PI * 2 - Math.PI / 2;
      const x1 = cx + radius * Math.cos(startAngle);
      const y1 = cy + radius * Math.sin(startAngle);
      const x2 = cx + radius * Math.cos(endAngle);
      const y2 = cy + radius * Math.sin(endAngle);
      const largeArc = s.percent > 50 ? 1 : 0;
      const d = `M ${cx} ${cy} L ${x1} ${y1} A ${radius} ${radius} 0 ${largeArc} 1 ${x2} ${y2} Z`;
      return <path key={idx} d={d} fill={col} stroke="#FFFFFF" strokeWidth="2" />;
    });

    return (
      <div className="my-4 flex flex-col sm:flex-row items-center justify-center gap-4 bg-[#F7FBF8] rounded-2xl border border-[#DCECE1] p-4">
        <svg viewBox="0 0 170 170" className="w-36 h-36 shrink-0">
          {paths}
        </svg>
        <div className="space-y-2 text-sm">
          {p.title && <p className="font-bold text-[#14261C]">{p.title}</p>}
          {slices.map((s, idx) => (
            <div key={idx} className="flex items-center gap-2">
              <span
                className="w-3.5 h-3.5 rounded-full inline-block border border-white"
                style={{ backgroundColor: SLICE_PALETTE[idx % SLICE_PALETTE.length] }}
              />
              <span className="font-medium text-[#334D3E]">{s.label}</span>
            </div>
          ))}
        </div>
      </div>
    );
  }

  // 5. 3D Box / Cube with gentle hover float
  if (spec.kind === "box_3d") {
    return (
      <div className="my-4 flex justify-center">
        <svg viewBox="0 0 300 195" className="w-full max-w-[310px] bg-[#F7FBF8] rounded-2xl border border-[#DCECE1] p-2">
          <g>
            <animateTransform
              attributeName="transform"
              type="translate"
              values="0 0; 0 -4; 0 0"
              dur="4.2s"
              repeatCount="indefinite"
            />
            <rect x="65" y="70" width="130" height="80" fill="#DCFCE7" fillOpacity="0.85" stroke="#15803D" strokeWidth="2.5" />
            <polygon points="65,70 115,35 245,35 195,70" fill="#FFFFFF" stroke="#15803D" strokeWidth="2.5" strokeLinejoin="round" />
            <polygon points="195,70 245,35 245,115 195,150" fill="#BBF7D0" fillOpacity="0.85" stroke="#15803D" strokeWidth="2.5" strokeLinejoin="round" />
          </g>
          <text x="130" y="174" textAnchor="middle" className="text-xs font-bold fill-[#14261C]">Dài: {p.length_label}</text>
          <text x="234" y="144" className="text-xs font-bold fill-[#14261C]">Rộng: {p.width_label}</text>
          <text x="16" y="114" className="text-xs font-bold fill-[#15803D]">Cao: {p.height_label}</text>
        </svg>
      </div>
    );
  }

  // 6. Animated Motion Line (Toán chuyển động đều — vehicles gliding along road A-B!)
  if (spec.kind === "motion_line") {
    const mode = p.mode || "opposite"; // "opposite" | "single" | "same"
    return (
      <div className="my-4 flex justify-center">
        <svg viewBox="0 0 380 125" className="w-full max-w-[390px] bg-[#F7FBF8] rounded-2xl border border-[#DCECE1] p-2.5">
          {/* Road line */}
          <line x1="36" y1="78" x2="344" y2="78" stroke="#15803D" strokeWidth="4.5" strokeLinecap="round" />
          <line x1="48" y1="78" x2="332" y2="78" stroke="#DCFCE7" strokeWidth="1.5" strokeDasharray="8 6" />
          <circle cx="36" cy="78" r="6" fill="#166534" />
          <circle cx="344" cy="78" r="6" fill="#166534" />
          <text x="36" y="102" textAnchor="middle" className="text-sm font-bold fill-[#14261C]">A</text>
          <text x="344" y="102" textAnchor="middle" className="text-sm font-bold fill-[#14261C]">B</text>
          <text x="190" y="106" textAnchor="middle" className="text-xs font-bold fill-[#15803D]">{p.distance_label}</text>

          {/* Left moving vehicle (gliding right ->) */}
          <g>
            <animateTransform
              attributeName="transform"
              type="translate"
              values={mode === "single" ? "46 54; 275 54; 46 54" : "46 54; 154 54; 46 54"}
              dur="4.8s"
              repeatCount="indefinite"
            />
            <rect x="0" y="4" width="32" height="14" rx="5" fill="#16A34A" />
            <rect x="6" y="0" width="16" height="8" rx="3" fill="#86EFAC" />
            <circle cx="7" cy="19" r="3.5" fill="#14261C" />
            <circle cx="25" cy="19" r="3.5" fill="#14261C" />
          </g>

          {/* Right moving vehicle (for opposite direction <-) */}
          {mode !== "single" && p.right_label && (
            <g>
              <animateTransform
                attributeName="transform"
                type="translate"
                values="302 54; 198 54; 302 54"
                dur="4.8s"
                repeatCount="indefinite"
              />
              <rect x="0" y="4" width="32" height="14" rx="5" fill="#166534" />
              <rect x="10" y="0" width="16" height="8" rx="3" fill="#DCFCE7" />
              <circle cx="7" cy="19" r="3.5" fill="#14261C" />
              <circle cx="25" cy="19" r="3.5" fill="#14261C" />
            </g>
          )}

          {/* Velocity badges */}
          <rect x="28" y="12" width="142" height="26" rx="13" fill="#16A34A" />
          <text x="99" y="29" textAnchor="middle" className="text-[11px] font-bold fill-white">{p.left_label}</text>
          {p.right_label && (
            <>
              <rect x="210" y="12" width="142" height="26" rx="13" fill="#166534" />
              <text x="281" y="29" textAnchor="middle" className="text-[11px] font-bold fill-white">{p.right_label}</text>
            </>
          )}
        </svg>
      </div>
    );
  }

  // 7. Bar Model (Sơ đồ đoạn thẳng — animated segments with contrasting green shades)
  if (spec.kind === "bar_model") {
    const rows: Array<{ label: string; parts: number }> = p.rows || [];
    return (
      <div className="my-4 bg-[#F7FBF8] rounded-2xl border border-[#DCECE1] p-4 space-y-2.5 max-w-md mx-auto">
        {rows.map((row, rIdx) => (
          <div key={rIdx} className="flex items-center gap-3">
            <span className="w-24 text-xs sm:text-sm font-bold text-[#14261C] shrink-0">{row.label}</span>
            <div className="flex gap-1 flex-1">
              {Array.from({ length: row.parts }).map((_, i) => (
                <motion.div
                  key={i}
                  initial={{ scaleX: 0 }}
                  animate={{ scaleX: 1 }}
                  transition={{ duration: 0.3, delay: i * 0.06 }}
                  style={{
                    originX: 0,
                    backgroundColor: rIdx % 2 === 0 ? "#16A34A" : "#86EFAC",
                  }}
                  className="h-7 flex-1 max-w-[54px] rounded-lg border-2 border-white shadow-sm"
                />
              ))}
            </div>
          </div>
        ))}
        {p.total_label && (
          <p className="text-xs font-bold text-[#15803D] pt-1 text-right">{p.total_label}</p>
        )}
      </div>
    );
  }

  // 8. NEW: Animated Fraction Bar (Băng giấy chia phần phân số chuẩn SGK Toán 5)
  if (spec.kind === "fraction_bar") {
    const bars: Array<{ label: string; numerator: number; denominator: number }> = p.bars || [];
    return (
      <div className="my-4 bg-[#F7FBF8] rounded-2xl border border-[#DCECE1] p-4 space-y-3 max-w-md mx-auto">
        {p.title && <div className="text-xs font-bold text-[#15803D]">{p.title}</div>}
        {bars.map((bar, bIdx) => (
          <div key={bIdx} className="space-y-1">
            <div className="flex items-center justify-between text-xs font-bold text-[#14261C]">
              <span>{bar.label}</span>
              <span className="text-[#15803D]">{bar.numerator}/{bar.denominator}</span>
            </div>
            <div className="flex gap-1 h-8 rounded-xl overflow-hidden bg-white p-1 border border-[#DCECE1]">
              {Array.from({ length: Math.max(1, bar.denominator) }).map((_, i) => {
                const filled = i < bar.numerator;
                return (
                  <motion.div
                    key={i}
                    initial={{ scaleY: 0 }}
                    animate={{ scaleY: 1 }}
                    transition={{ duration: 0.28, delay: bIdx * 0.12 + i * 0.04 }}
                    className={`flex-1 rounded-md ${
                      filled
                        ? bIdx % 2 === 0
                          ? "bg-[#16A34A]"
                          : "bg-[#22C55E]"
                        : "bg-[#EBF3ED]"
                    }`}
                  />
                );
              })}
            </div>
          </div>
        ))}
      </div>
    );
  }

  // 9. NEW: Decimal Place-Value Chart (Bảng hàng số thập phân có ô nhấn nổi bật)
  if (spec.kind === "place_value") {
    const columns: Array<{ title: string; digit: string; highlight?: boolean }> = p.columns || [];
    const commaAfterIndex: number = typeof p.comma_after_index === "number" ? p.comma_after_index : -1;
    return (
      <div className="my-4 bg-[#F7FBF8] rounded-2xl border border-[#DCECE1] p-4 max-w-xl mx-auto overflow-x-auto">
        {p.title && <div className="text-xs font-bold text-[#15803D] mb-2.5">{p.title}</div>}
        <div className="flex items-stretch justify-center gap-1.5 min-w-[300px]">
          {columns.map((col, idx) => (
            <React.Fragment key={idx}>
              <motion.div
                initial={{ opacity: 0, y: 8 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.3, delay: idx * 0.05 }}
                className={`flex-1 min-w-[66px] rounded-xl border p-2 text-center ${
                  col.highlight
                    ? "bg-[#FEF9C3] border-[#FACC15] ring-2 ring-[#FACC15]/40"
                    : "bg-white border-[#DCECE1]"
                }`}
              >
                <div className="text-[11px] font-semibold text-[#4B6356] leading-tight min-h-[28px] flex items-center justify-center">
                  {col.title}
                </div>
                <div className={`text-2xl font-bold mt-1 ${col.highlight ? "text-[#854D0E]" : "text-[#14261C]"}`}>
                  {col.digit}
                </div>
              </motion.div>
              {idx === commaAfterIndex && (
                <div className="flex items-end pb-2 px-0.5 text-3xl font-black text-[#16A34A]">,</div>
              )}
            </React.Fragment>
          ))}
        </div>
      </div>
    );
  }

  // 10. NEW: 10x10 Hundred-Square Percent Grid (Lưới 100 ô vuông tỉ số phần trăm chuẩn SGK Toán 5)
  if (spec.kind === "percent_grid") {
    const shadedCount = Math.max(0, Math.min(100, Number(p.shaded_count || 0)));
    return (
      <div className="my-4 bg-[#F7FBF8] rounded-2xl border border-[#DCECE1] p-4 max-w-xs mx-auto text-center space-y-2.5">
        {p.title && <div className="text-xs font-bold text-[#15803D]">{p.title}</div>}
        <div className="grid grid-cols-10 gap-1 p-2 bg-white rounded-xl border border-[#DCECE1]">
          {Array.from({ length: 100 }).map((_, i) => {
            const filled = i < shadedCount;
            return (
              <motion.div
                key={i}
                initial={{ scale: filled ? 0.6 : 1, opacity: filled ? 0.2 : 1 }}
                animate={{ scale: 1, opacity: 1 }}
                transition={{ duration: 0.25, delay: filled ? Math.floor(i / 10) * 0.04 : 0 }}
                className={`aspect-square rounded-[3px] ${
                  filled ? "bg-[#16A34A]" : "bg-[#EBF3ED]"
                }`}
              />
            );
          })}
        </div>
        {p.caption && <div className="text-xs font-semibold text-[#4B6356]">{p.caption}</div>}
      </div>
    );
  }

  // 11. NEW: Animated Analog Clock (Đồng hồ minh họa Số đo thời gian — Chương 7)
  if (spec.kind === "clock_time") {
    const hour = Number(p.hour ?? 7);
    const minute = Number(p.minute ?? 30);
    const hourAngle = ((hour % 12) + minute / 60) * 30;
    const minuteAngle = minute * 6;
    return (
      <div className="my-4 flex flex-col items-center justify-center gap-2">
        <svg viewBox="0 0 180 180" className="w-36 h-36 bg-[#F7FBF8] rounded-full border-4 border-[#16A34A] shadow-sm">
          <circle cx="90" cy="90" r="80" fill="#FFFFFF" />
          {Array.from({ length: 12 }).map((_, i) => {
            const ang = (i * 30 - 90) * (Math.PI / 180);
            const x1 = 90 + Math.cos(ang) * 66;
            const y1 = 90 + Math.sin(ang) * 66;
            const x2 = 90 + Math.cos(ang) * 74;
            const y2 = 90 + Math.sin(ang) * 74;
            return (
              <line
                key={i}
                x1={x1}
                y1={y1}
                x2={x2}
                y2={y2}
                stroke={i % 3 === 0 ? "#166534" : "#86EFAC"}
                strokeWidth={i % 3 === 0 ? 3 : 2}
                strokeLinecap="round"
              />
            );
          })}
          <text x="90" y="34" textAnchor="middle" className="text-xs font-bold fill-[#14261C]">12</text>
          <text x="150" y="94" textAnchor="middle" className="text-xs font-bold fill-[#14261C]">3</text>
          <text x="90" y="156" textAnchor="middle" className="text-xs font-bold fill-[#14261C]">6</text>
          <text x="30" y="94" textAnchor="middle" className="text-xs font-bold fill-[#14261C]">9</text>

          {/* Hour Hand */}
          <line
            x1="90"
            y1="90"
            x2="90"
            y2="52"
            stroke="#14261C"
            strokeWidth="4.5"
            strokeLinecap="round"
            transform={`rotate(${hourAngle} 90 90)`}
          />
          {/* Minute Hand */}
          <line
            x1="90"
            y1="90"
            x2="90"
            y2="38"
            stroke="#16A34A"
            strokeWidth="3.2"
            strokeLinecap="round"
            transform={`rotate(${minuteAngle} 90 90)`}
          />
          {/* Smooth sweeping second indicator */}
          <g>
            <animateTransform
              attributeName="transform"
              type="rotate"
              from="0 90 90"
              to="360 90 90"
              dur="12s"
              repeatCount="indefinite"
            />
            <line x1="90" y1="90" x2="90" y2="34" stroke="#EAB308" strokeWidth="1.5" strokeLinecap="round" />
          </g>
          <circle cx="90" cy="90" r="4.5" fill="#166534" />
        </svg>
        {p.caption && <span className="text-xs font-semibold text-[#15803D]">{p.caption}</span>}
      </div>
    );
  }

  return null;
}
