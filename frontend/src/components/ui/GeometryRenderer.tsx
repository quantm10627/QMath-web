"use client";

import React from "react";

interface SvgSpec {
  kind: string;
  params: Record<string, any>;
}

const SLICE_PALETTE = ["#16A34A", "#16A34A", "#86EFAC", "#15803D"];

/**
 * Dynamic SVG Math Geometry Renderer — strictly using the 3-color palette (Green + White + Yellow).
 */
export function GeometryRenderer({ spec }: { spec?: SvgSpec | null }) {
  if (!spec || !spec.kind) return null;
  const p = spec.params || {};

  if (spec.kind === "triangle") {
    const verts = p.vertices || ["A", "B", "C"];
    return (
      <div className="my-4 flex justify-center">
        <svg viewBox="0 0 320 190" className="w-full max-w-[320px] bg-[#F7FBF8] rounded-2xl border border-[#DCECE1] p-2">
          <polygon points="150,25 45,155 275,155" fill="#DCFCE7" fillOpacity="0.7" stroke="#15803D" strokeWidth="2.8" />
          <line x1="150" y1="25" x2="150" y2="155" stroke="#166534" strokeWidth="2.4" strokeDasharray="6 4" />
          {p.show_right_angle && (
            <polyline points="150,141 164,141 164,155" fill="none" stroke="#166534" strokeWidth="2" />
          )}
          <text x="145" y="18" className="text-sm font-bold fill-[#14261C]">{verts[0]}</text>
          <text x="30" y="168" className="text-sm font-bold fill-[#14261C]">{verts[1]}</text>
          <text x="280" y="168" className="text-sm font-bold fill-[#14261C]">{verts[2]}</text>
          <text x="156" y="98" className="text-xs font-bold fill-[#15803D]">{p.height_label || "h"}</text>
          <text x="160" y="178" textAnchor="middle" className="text-xs font-bold fill-[#15803D]">{p.base_label || "a"}</text>
        </svg>
      </div>
    );
  }

  if (spec.kind === "trapezoid") {
    return (
      <div className="my-4 flex justify-center">
        <svg viewBox="0 0 320 190" className="w-full max-w-[320px] bg-[#F7FBF8] rounded-2xl border border-[#DCECE1] p-2">
          <polygon points="95,35 225,35 280,150 40,150" fill="#EBF9EF" fillOpacity="0.75" stroke="#15803D" strokeWidth="2.8" />
          <line x1="95" y1="35" x2="95" y2="150" stroke="#166534" strokeWidth="2.4" strokeDasharray="6 4" />
          <polyline points="95,138 107,138 107,150" fill="none" stroke="#166534" strokeWidth="2" />
          <text x="160" y="24" textAnchor="middle" className="text-xs font-bold fill-[#14261C]">{p.top_label}</text>
          <text x="160" y="172" textAnchor="middle" className="text-xs font-bold fill-[#14261C]">{p.bottom_label}</text>
          <text x="102" y="98" className="text-xs font-bold fill-[#15803D]">{p.height_label}</text>
        </svg>
      </div>
    );
  }

  if (spec.kind === "circle") {
    const shaded = Boolean(p.shaded);
    return (
      <div className="my-4 flex justify-center">
        <svg viewBox="0 0 260 195" className="w-full max-w-[260px] bg-[#F7FBF8] rounded-2xl border border-[#DCECE1] p-2">
          {shaded && (
            <rect x="65" y="25" width="130" height="130" fill="#BCE5C9" fillOpacity="0.45" stroke="#15803D" strokeWidth="2.8" />
          )}
          <circle cx="130" cy="90" r="65" fill={shaded ? "#FFFFFF" : "#DCFCE7"} fillOpacity={shaded ? "1" : "0.75"} stroke="#16A34A" strokeWidth="2.8" />
          <circle cx="130" cy="90" r="3.5" fill="#14261C" />
          <line x1="130" y1="90" x2="195" y2="90" stroke="#166534" strokeWidth="2.4" />
          <text x="130" y="178" textAnchor="middle" className="text-xs font-bold fill-[#14261C]">{p.radius_label}</text>
        </svg>
      </div>
    );
  }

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

  if (spec.kind === "box_3d") {
    return (
      <div className="my-4 flex justify-center">
        <svg viewBox="0 0 300 190" className="w-full max-w-[300px] bg-[#F7FBF8] rounded-2xl border border-[#DCECE1] p-2">
          <rect x="65" y="70" width="130" height="80" fill="#DCFCE7" fillOpacity="0.8" stroke="#15803D" strokeWidth="2.5" />
          <polygon points="65,70 115,35 245,35 195,70" fill="#FFFFFF" stroke="#15803D" strokeWidth="2.5" />
          <polygon points="195,70 245,35 245,115 195,150" fill="#BBF7D0" fillOpacity="0.8" stroke="#15803D" strokeWidth="2.5" />
          <text x="130" y="170" textAnchor="middle" className="text-xs font-bold fill-[#14261C]">Dài: {p.length_label}</text>
          <text x="234" y="142" className="text-xs font-bold fill-[#14261C]">Rộng: {p.width_label}</text>
          <text x="20" y="114" className="text-xs font-bold fill-[#15803D]">Cao: {p.height_label}</text>
        </svg>
      </div>
    );
  }

  if (spec.kind === "motion_line") {
    return (
      <div className="my-4 flex justify-center">
        <svg viewBox="0 0 360 115" className="w-full max-w-[360px] bg-[#F7FBF8] rounded-2xl border border-[#DCECE1] p-2">
          <line x1="35" y1="68" x2="325" y2="68" stroke="#15803D" strokeWidth="4" strokeLinecap="round" />
          <circle cx="35" cy="68" r="6" fill="#15803D" />
          <circle cx="325" cy="68" r="6" fill="#15803D" />
          <text x="35" y="92" textAnchor="middle" className="text-sm font-bold fill-[#14261C]">A</text>
          <text x="325" y="92" textAnchor="middle" className="text-sm font-bold fill-[#14261C]">B</text>
          <text x="180" y="96" textAnchor="middle" className="text-xs font-bold fill-[#15803D]">{p.distance_label}</text>
          <rect x="40" y="22" width="128" height="26" rx="8" fill="#16A34A" />
          <text x="104" y="39" textAnchor="middle" className="text-xs font-bold fill-white">{p.left_label}</text>
          <rect x="192" y="22" width="128" height="26" rx="8" fill="#16A34A" />
          <text x="256" y="39" textAnchor="middle" className="text-xs font-bold fill-[#14261C]">{p.right_label}</text>
        </svg>
      </div>
    );
  }

  if (spec.kind === "bar_model") {
    const rows: Array<{ label: string; parts: number }> = p.rows || [];
    return (
      <div className="my-4 bg-[#F7FBF8] rounded-2xl border border-[#DCECE1] p-4 space-y-2.5 max-w-md mx-auto">
        {rows.map((row, rIdx) => (
          <div key={rIdx} className="flex items-center gap-3">
            <span className="w-24 text-xs sm:text-sm font-bold text-[#14261C] shrink-0">{row.label}</span>
            <div className="flex gap-1 flex-1">
              {Array.from({ length: row.parts }).map((_, i) => (
                <div
                  key={i}
                  className="h-7 flex-1 max-w-[54px] rounded-lg border-2 border-white shadow-sm"
                  style={{ backgroundColor: rIdx % 2 === 0 ? "#16A34A" : "#16A34A" }}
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

  return null;
}
