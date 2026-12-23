"use client";

import React from "react";
import { motion } from "framer-motion";

export type MascotMood = "happy" | "celebrate" | "thinking" | "encourage" | "focus";

interface MascotPandaProps {
  mood?: MascotMood;
  size?: number;
  hatKey?: string | null;
  glassesKey?: string | null;
  outfitKey?: string | null;
  frameKey?: string | null;
  animate?: boolean;
  className?: string;
}

/**
 * Custom Layered Vector SVG Mascot: Gấu Trúc Pipo (Strict Green + White + Yellow palette).
 */
export function MascotPanda({
  mood = "happy",
  size = 120,
  hatKey,
  glassesKey,
  outfitKey,
  frameKey,
  animate = false,
  className = "",
}: MascotPandaProps) {
  const frameStroke =
    frameKey === "frame_rainbow"
      ? "url(#pandaGreenGold)"
      : frameKey === "frame_galaxy"
      ? "url(#pandaForestGold)"
      : "#DCECE1";

  const svgContent = (
    <svg
      width={size}
      height={size}
      viewBox="0 0 140 140"
      fill="none"
      xmlns="http://www.w3.org/2000/svg"
      className={className}
      aria-label="Gấu Trúc Pipo QMath"
    >
      <defs>
        <linearGradient id="pandaGreenGold" x1="0" y1="0" x2="140" y2="140" gradientUnits="userSpaceOnUse">
          <stop offset="0%" stopColor="#16A34A" />
          <stop offset="55%" stopColor="#22C55E" />
          <stop offset="100%" stopColor="#FACC15" />
        </linearGradient>
        <linearGradient id="pandaForestGold" x1="0" y1="0" x2="140" y2="140" gradientUnits="userSpaceOnUse">
          <stop offset="0%" stopColor="#14532D" />
          <stop offset="50%" stopColor="#16A34A" />
          <stop offset="100%" stopColor="#EAB308" />
        </linearGradient>
      </defs>

      {frameKey && (
        <circle cx="70" cy="72" r="64" fill="#F2FBF5" stroke={frameStroke} strokeWidth="5.5" />
      )}

      {/* Outfit Back Layer: Golden-trimmed Green Hero Cape */}
      {outfitKey === "outfit_cape" && (
        <path d="M35 84 L21 124 Q70 132 119 124 L105 84 Z" fill="#16A34A" stroke="#CA8A04" strokeWidth="2.4" />
      )}

      {/* Panda Round Ears */}
      <circle cx="40" cy="36" r="13" fill="#1F2937" />
      <circle cx="100" cy="36" r="13" fill="#1F2937" />
      <circle cx="40" cy="36" r="6" fill="#374151" />
      <circle cx="100" cy="36" r="6" fill="#374151" />

      {/* Lower Body & Chubby Tummy */}
      <ellipse cx="70" cy="100" rx="33" ry="26" fill="#FFFFFF" stroke="#1F2937" strokeWidth="2.8" />
      <path d="M40 90 Q70 100 100 90 Q103 102 97 109 Q70 97 43 109 Q37 102 40 90 Z" fill="#1F2937" />

      {/* Panda Arms */}
      {mood === "celebrate" ? (
        <>
          <ellipse cx="30" cy="76" rx="10" ry="16" transform="rotate(-38 30 76)" fill="#1F2937" />
          <ellipse cx="110" cy="76" rx="10" ry="16" transform="rotate(38 110 76)" fill="#1F2937" />
        </>
      ) : mood === "encourage" ? (
        <>
          <ellipse cx="33" cy="94" rx="9.5" ry="15" transform="rotate(18 33 94)" fill="#1F2937" />
          <ellipse cx="109" cy="78" rx="9.5" ry="15" transform="rotate(34 109 78)" fill="#1F2937" />
        </>
      ) : (
        <>
          <ellipse cx="34" cy="96" rx="9.5" ry="15" transform="rotate(20 34 96)" fill="#1F2937" />
          <ellipse cx="106" cy="96" rx="9.5" ry="15" transform="rotate(-20 106 96)" fill="#1F2937" />
        </>
      )}

      {/* Fresh Green Bamboo Sprig */}
      {(mood === "happy" || mood === "focus") && (
        <g>
          <path d="M107 95 L118 72" stroke="#15803D" strokeWidth="3" strokeLinecap="round" />
          <ellipse cx="121" cy="73" rx="6.5" ry="3.2" transform="rotate(-24 121 73)" fill="#16A34A" />
          <ellipse cx="113" cy="80" rx="5.5" ry="2.8" transform="rotate(-140 113 80)" fill="#4ADE80" />
        </g>
      )}

      {/* Panda Feet */}
      <ellipse cx="52" cy="121" rx="11" ry="7.5" fill="#1F2937" />
      <ellipse cx="88" cy="121" rx="11" ry="7.5" fill="#1F2937" />
      <ellipse cx="52" cy="122" rx="4.5" ry="3" fill="#4B5563" />
      <ellipse cx="88" cy="122" rx="4.5" ry="3" fill="#4B5563" />

      {/* Main Round Head */}
      <ellipse cx="70" cy="61" rx="39" ry="34" fill="#FFFFFF" stroke="#1F2937" strokeWidth="2.8" />

      {/* Signature Eye Patches */}
      <ellipse cx="52" cy="61" rx="12" ry="14" transform="rotate(-14 52 61)" fill="#1F2937" />
      <ellipse cx="88" cy="61" rx="12" ry="14" transform="rotate(14 88 61)" fill="#1F2937" />

      {/* Expressive Eyes */}
      {mood === "celebrate" ? (
        <>
          <path d="M47 61 Q52 54 57 61" stroke="#FFFFFF" strokeWidth="3.2" strokeLinecap="round" />
          <path d="M83 61 Q88 54 93 61" stroke="#FFFFFF" strokeWidth="3.2" strokeLinecap="round" />
        </>
      ) : mood === "thinking" ? (
        <>
          <circle cx="54" cy="58" r="5" fill="#FFFFFF" />
          <circle cx="90" cy="58" r="5" fill="#FFFFFF" />
          <circle cx="55.5" cy="57" r="2.6" fill="#14261C" />
          <circle cx="91.5" cy="57" r="2.6" fill="#14261C" />
          <circle cx="56.5" cy="56" r="1.1" fill="#FFFFFF" />
          <circle cx="92.5" cy="56" r="1.1" fill="#FFFFFF" />
        </>
      ) : (
        <>
          <circle cx="53" cy="60" r="5.2" fill="#FFFFFF" />
          <circle cx="87" cy="60" r="5.2" fill="#FFFFFF" />
          <circle cx="53.8" cy="60.4" r="2.8" fill="#14261C" />
          <circle cx="87.8" cy="60.4" r="2.8" fill="#14261C" />
          <circle cx="55" cy="58.6" r="1.3" fill="#FFFFFF" />
          <circle cx="89" cy="58.6" r="1.3" fill="#FFFFFF" />
        </>
      )}

      {/* Warm Golden Cheeks */}
      <ellipse cx="40" cy="72" rx="5.5" ry="3.2" fill="#FDE047" opacity="0.7" />
      <ellipse cx="100" cy="72" rx="5.5" ry="3.2" fill="#FDE047" opacity="0.7" />

      {/* Nose & Smile */}
      <ellipse cx="70" cy="69" rx="5.2" ry="3.6" fill="#1F2937" />
      {mood === "thinking" ? (
        <path d="M66 77 Q70 75 74 77" stroke="#1F2937" strokeWidth="2.4" strokeLinecap="round" />
      ) : (
        <path
          d="M62 75 Q66 80 70 76 Q74 80 78 75"
          stroke="#1F2937"
          strokeWidth="2.4"
          strokeLinecap="round"
          strokeLinejoin="round"
        />
      )}

      {/* Outfit Front Layer */}
      {outfitKey === "outfit_scarf" && (
        <g>
          <rect x="44" y="88" width="52" height="10" rx="5" fill="#16A34A" />
          <path d="M78 95 L88 113 L76 114 L70 96 Z" fill="#15803D" />
        </g>
      )}
      {outfitKey === "outfit_bowtie" && (
        <g>
          <path d="M70 93 L57 86 L57 100 Z" fill="#16A34A" />
          <path d="M70 93 L83 86 L83 100 Z" fill="#16A34A" />
          <circle cx="70" cy="93" r="3.4" fill="#FACC15" />
        </g>
      )}

      {/* Glasses Layer */}
      {glassesKey === "glasses_genius" && (
        <g stroke="#14261C" strokeWidth="2.6" fill="#FFFFFF" fillOpacity="0.18">
          <circle cx="52" cy="60" r="13.5" />
          <circle cx="88" cy="60" r="13.5" />
          <line x1="65.5" y1="60" x2="74.5" y2="60" />
        </g>
      )}
      {glassesKey === "glasses_star" && (
        <g stroke="#EAB308" strokeWidth="2.8" fill="#FEF08A" fillOpacity="0.25">
          <circle cx="52" cy="60" r="14.5" />
          <circle cx="88" cy="60" r="14.5" />
          <line x1="66.5" y1="60" x2="73.5" y2="60" />
        </g>
      )}
      {glassesKey === "glasses_cyber" && (
        <rect x="36" y="51" width="68" height="18" rx="9" fill="#22C55E" fillOpacity="0.35" stroke="#15803D" strokeWidth="2.6" />
      )}

      {/* Hat Layer */}
      {hatKey === "hat_crown" && (
        <path
          d="M47 32 L53 12 L63 24 L70 8 L77 24 L87 12 L93 32 Z"
          fill="#FACC15"
          stroke="#CA8A04"
          strokeWidth="2.2"
          strokeLinejoin="round"
        />
      )}
      {hatKey === "hat_wizard" && (
        <g>
          <ellipse cx="70" cy="31" rx="34" ry="7" fill="#15803D" />
          <path d="M46 31 L70 2 L94 31 Z" fill="#16A34A" stroke="#14532D" strokeWidth="2" />
          <circle cx="70" cy="19" r="3.4" fill="#FACC15" />
        </g>
      )}
      {hatKey === "hat_astronaut" && (
        <circle cx="70" cy="58" r="46" stroke="#16A34A" strokeWidth="3.5" fill="#DCFCE7" fillOpacity="0.16" />
      )}
      {hatKey === "hat_explorer" && (
        <g>
          <ellipse cx="70" cy="32" rx="34" ry="6.5" fill="#CA8A04" />
          <path d="M48 32 Q70 9 92 32 Z" fill="#EAB308" />
          <rect x="49" y="27" width="42" height="4" fill="#15803D" />
        </g>
      )}

      {/* Celebration Sparkles (Green & Yellow only) */}
      {mood === "celebrate" && (
        <g>
          <circle cx="19" cy="30" r="4" fill="#FACC15" />
          <circle cx="122" cy="24" r="4.5" fill="#16A34A" />
          <circle cx="124" cy="54" r="3" fill="#EAB308" />
        </g>
      )}
    </svg>
  );

  if (!animate) return svgContent;

  return (
    <motion.div
      animate={{ y: [0, -5, 0] }}
      transition={{ duration: 3.6, repeat: Infinity, ease: "easeInOut" }}
      className="inline-flex"
    >
      {svgContent}
    </motion.div>
  );
}
