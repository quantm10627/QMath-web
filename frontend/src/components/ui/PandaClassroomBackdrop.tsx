"use client";

import React from "react";

interface PandaClassroomBackdropProps {
  variant?: "hero" | "login";
}

/**
 * Full-Screen Living Bamboo Forest Classroom Background (Video-like Ambient Motion).
 * Combines the silky-smooth 16:9 minimalist bamboo classroom scene (1344x756) with:
 * - Subtle cinematic camera breathing (CSS @keyframes on inner wrapper)
 * - Elder teacher panda's smooth wooden pointer stick gliding from paw (432, 466)
 * - Swaying bamboo leaf clusters attached to left & right bamboo stalks in the breeze
 * - Pointed bamboo leaves drifting diagonally across the sunlit clearing
 * - Soft breathing sunbeams and sunlit forest motes
 */
export function PandaClassroomBackdrop({ variant = "hero" }: PandaClassroomBackdropProps) {
  const isLogin = variant === "login";

  return (
    <div
      aria-hidden="true"
      className="qmath-scene-viewport pointer-events-none select-none absolute inset-0 overflow-hidden bg-[#EEF8F0]"
    >
      {/* Coordinate-locked 16:9 Stage (image + SVG share exact 1344x756 space) */}
      <div className="qmath-scene-stage">
        <div className="relative w-full h-full qmath-video-breath">
          {/* eslint-disable-next-line @next/next/no-img-element */}
          <img
            src="/images/bamboo-panda-classroom-smooth.jpg"
            alt=""
            decoding="async"
            className="w-full h-full object-fill block"
          />

          {/* Pixel-locked Lineless Smooth Animated SVG Layer */}
          <svg
            viewBox="0 0 1344 756"
            fill="none"
            xmlns="http://www.w3.org/2000/svg"
            className="absolute inset-0 w-full h-full"
          >
            <defs>
              <linearGradient id="smoothPointerWood" x1="450" y1="478" x2="305" y2="402" gradientUnits="userSpaceOnUse">
                <stop offset="0%" stopColor="#C98D50" />
                <stop offset="50%" stopColor="#DFAD72" />
                <stop offset="100%" stopColor="#EBC692" />
              </linearGradient>
              <radialGradient id="softTipGlow" cx="50%" cy="50%" r="50%">
                <stop offset="0%" stopColor="#FEF08A" stopOpacity="0.7" />
                <stop offset="100%" stopColor="#FEF08A" stopOpacity="0" />
              </radialGradient>
              <linearGradient id="sunbeamRay" x1="100%" y1="0%" x2="35%" y2="100%">
                <stop offset="0%" stopColor="#FFFFFF" stopOpacity="0.42" />
                <stop offset="55%" stopColor="#FEF9C3" stopOpacity="0.16" />
                <stop offset="100%" stopColor="#FFFFFF" stopOpacity="0" />
              </linearGradient>
            </defs>

            {/* 1. Soft Breathing Diagonal Sunbeams (matches top-right light direction) */}
            <g>
              <polygon points="880,0 1040,0 590,540 430,540" fill="url(#sunbeamRay)">
                <animate
                  attributeName="opacity"
                  values="0.25; 0.72; 0.25"
                  dur="7.5s"
                  repeatCount="indefinite"
                />
              </polygon>
              <polygon points="1080,0 1200,0 790,520 670,520" fill="url(#sunbeamRay)">
                <animate
                  attributeName="opacity"
                  values="0.55; 0.18; 0.55"
                  dur="9s"
                  repeatCount="indefinite"
                />
              </polygon>
            </g>

            {/* 2. Swaying Bamboo Leaf Clusters Attached to Left & Right Stalks (Wind Effect) */}
            {/* Top-left branch cluster */}
            <g>
              <animateTransform
                attributeName="transform"
                type="rotate"
                values="-5 112 162; 6 112 162; -3 112 162; 4 112 162; -5 112 162"
                calcMode="spline"
                keyTimes="0; 0.28; 0.54; 0.78; 1"
                keySplines="0.45 0 0.2 1; 0.45 0 0.2 1; 0.45 0 0.2 1; 0.45 0 0.2 1"
                dur="5.4s"
                repeatCount="indefinite"
              />
              <path d="M112 162 Q158 136 206 146 Q162 162 112 162 Z" fill="#5DAA72" opacity="0.88" />
              <path d="M114 162 Q152 168 194 188 Q148 182 114 162 Z" fill="#77BE89" opacity="0.85" />
              <path d="M110 160 Q140 120 176 106 Q146 138 110 160 Z" fill="#4B9761" opacity="0.82" />
            </g>

            {/* Mid-left lower hanging cluster */}
            <g>
              <animateTransform
                attributeName="transform"
                type="rotate"
                values="4 76 285; -7 76 285; 3 76 285; -5 76 285; 4 76 285"
                calcMode="spline"
                keyTimes="0; 0.3; 0.55; 0.8; 1"
                keySplines="0.45 0 0.2 1; 0.45 0 0.2 1; 0.45 0 0.2 1; 0.45 0 0.2 1"
                dur="6.2s"
                repeatCount="indefinite"
              />
              <path d="M76 285 Q34 256 2 262 Q38 278 76 285 Z" fill="#55A36A" opacity="0.86" />
              <path d="M76 287 Q42 296 14 322 Q50 308 76 287 Z" fill="#7AC28C" opacity="0.82" />
            </g>

            {/* Top-right main swaying bamboo cluster */}
            <g>
              <animateTransform
                attributeName="transform"
                type="rotate"
                values="5 1236 142; -8 1236 142; 3 1236 142; -6 1236 142; 5 1236 142"
                calcMode="spline"
                keyTimes="0; 0.26; 0.52; 0.78; 1"
                keySplines="0.45 0 0.2 1; 0.45 0 0.2 1; 0.45 0 0.2 1; 0.45 0 0.2 1"
                dur="4.9s"
                repeatCount="indefinite"
              />
              <path d="M1236 142 Q1174 112 1114 126 Q1172 146 1236 142 Z" fill="#59A86E" opacity="0.9" />
              <path d="M1234 144 Q1182 154 1130 184 Q1186 172 1234 144 Z" fill="#77BE89" opacity="0.85" />
              <path d="M1238 140 Q1204 94 1160 76 Q1196 114 1238 140 Z" fill="#46925C" opacity="0.82" />
              <path d="M1238 142 Q1286 124 1334 138 Q1288 152 1238 142 Z" fill="#6BB680" opacity="0.84" />
            </g>

            {/* Mid-right gentle swaying cluster */}
            <g>
              <animateTransform
                attributeName="transform"
                type="rotate"
                values="-4 1252 270; 7 1252 270; -5 1252 270; 4 1252 270; -4 1252 270"
                calcMode="spline"
                keyTimes="0; 0.3; 0.58; 0.82; 1"
                keySplines="0.45 0 0.2 1; 0.45 0 0.2 1; 0.45 0 0.2 1; 0.45 0 0.2 1"
                dur="5.8s"
                repeatCount="indefinite"
              />
              <path d="M1252 270 Q1202 252 1158 268 Q1204 282 1252 270 Z" fill="#62AE77" opacity="0.86" />
              <path d="M1254 272 Q1212 292 1180 324 Q1222 304 1254 272 Z" fill="#82C693" opacity="0.82" />
            </g>

            {/* 3. Animated Teacher Wooden Pointer Stick — Pivoted at Elder Panda's Raised Paw (432, 466) */}
            <g>
              <animateTransform
                attributeName="transform"
                type="rotate"
                values="2 432 466; 14 432 466; 0 432 466; -11 432 466; -4 432 466; 10 432 466; 2 432 466"
                keyTimes="0; 0.2; 0.42; 0.62; 0.78; 0.91; 1"
                calcMode="spline"
                keySplines="0.45 0 0.2 1; 0.45 0 0.2 1; 0.45 0 0.2 1; 0.45 0 0.2 1; 0.45 0 0.2 1; 0.45 0 0.2 1"
                dur="5.2s"
                repeatCount="indefinite"
              />

              {/* Soft cast shadow on the chalkboard */}
              <path
                d="M448 481 L308 409"
                stroke="#0F2D1D"
                strokeOpacity="0.16"
                strokeWidth="9"
                strokeLinecap="round"
              />

              {/* Clean Lineless Tapered Wooden Pointer Stick (exact desk/board wood tone) */}
              <path
                d="M451 474 C453 475 453 479 450 480 L446 481 L306 407 C304 406 305 402 308 403 L451 474 Z"
                fill="url(#smoothPointerWood)"
              />

              {/* Subtle warm focus glow near the pointer tip */}
              <circle cx="306" cy="404" r="16" fill="url(#softTipGlow)">
                <animate
                  attributeName="opacity"
                  values="0.25; 0.8; 0.25"
                  dur="2.6s"
                  repeatCount="indefinite"
                />
              </circle>
            </g>

            {/* Lineless Charcoal Paw Thumb Wrap matching exact elder panda paw shade (#3B4146) */}
            <ellipse
              cx="432"
              cy="466"
              rx="10.5"
              ry="7"
              transform="rotate(-32 432 466)"
              fill="#3B4146"
            />

            {/* 4. Pointed Bamboo Leaves Drifting Gracefully Across the Forest Breeze */}
            {[
              { path: "1140 95; 980 175; 845 245; 690 335", rot: "-22; 12; -35; 8", dur: "11s", begin: "0s", fill: "#5EAD73", scale: 1 },
              { path: "1020 40; 880 120; 760 190; 610 280", rot: "15; -28; 18; -20", dur: "13s", begin: "3s", fill: "#7BC38D", scale: 0.88 },
              { path: "290 75; 210 155; 165 235; 95 320", rot: "20; -16; 32; -10", dur: "10.5s", begin: "1.6s", fill: "#69B77D", scale: 0.92 },
              { path: "1245 210; 1085 280; 945 345; 810 420", rot: "-15; 24; -28; 14", dur: "12s", begin: "5.5s", fill: "#86CC98", scale: 0.85 },
            ].map((leaf, idx) => (
              <g key={idx} opacity="0">
                <path
                  d={`M0 0 Q${15 * leaf.scale} ${-6.5 * leaf.scale} ${32 * leaf.scale} 0 Q${15 * leaf.scale} ${6.5 * leaf.scale} 0 0 Z`}
                  fill={leaf.fill}
                />
                <animateTransform
                  attributeName="transform"
                  type="translate"
                  values={leaf.path}
                  dur={leaf.dur}
                  begin={leaf.begin}
                  repeatCount="indefinite"
                />
                <animateTransform
                  attributeName="transform"
                  additive="sum"
                  type="rotate"
                  values={leaf.rot}
                  dur={leaf.dur}
                  begin={leaf.begin}
                  repeatCount="indefinite"
                />
                <animate
                  attributeName="opacity"
                  values="0; 0.82; 0.72; 0"
                  keyTimes="0; 0.16; 0.82; 1"
                  dur={leaf.dur}
                  begin={leaf.begin}
                  repeatCount="indefinite"
                />
              </g>
            ))}

            {/* 5. Soft Golden Sunlit Dust Motes Drifting Gently */}
            {[
              { cx: 560, cy: 230, r: 4.5, dur: "5.2s", begin: "0s" },
              { cx: 745, cy: 185, r: 3.8, dur: "6.0s", begin: "1.4s" },
              { cx: 660, cy: 295, r: 5, dur: "6.4s", begin: "2.3s" },
              { cx: 880, cy: 245, r: 4, dur: "5.6s", begin: "0.8s" },
            ].map((mote, i) => (
              <circle key={i} cx={mote.cx} cy={mote.cy} r={mote.r} fill="#FEF08A">
                <animate
                  attributeName="cy"
                  values={`${mote.cy}; ${mote.cy - 24}; ${mote.cy}`}
                  dur={mote.dur}
                  begin={mote.begin}
                  repeatCount="indefinite"
                />
                <animate
                  attributeName="opacity"
                  values="0.18; 0.72; 0.18"
                  dur={mote.dur}
                  begin={mote.begin}
                  repeatCount="indefinite"
                />
              </circle>
            ))}
          </svg>
        </div>
      </div>

      {/* Subtle Readability Veil — keeps upper headline super crisp while scene stays vivid */}
      {isLogin ? (
        <div className="absolute inset-0 bg-[#F7FBF8]/30 backdrop-blur-[1.5px]" />
      ) : (
        <div className="absolute inset-x-0 top-0 h-[36%] bg-gradient-to-b from-[#F7FBF8]/52 via-[#F7FBF8]/16 to-transparent" />
      )}
    </div>
  );
}
