"use client";

import React from "react";
import { clsx } from "clsx";

type Variant =
  | "emerald"
  | "sky"
  | "gold"
  | "violet"
  | "amber"
  | "ghost"
  | "danger"
  | "highlight";
type Size = "sm" | "md" | "lg";

interface QButtonProps extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: Variant;
  size?: Size;
  fullWidth?: boolean;
}

const SOLID_GREEN =
  "bg-[#16A34A] hover:bg-[#15803D] text-white border-b-[3px] border-[#166534] active:translate-y-[1px]";
const OUTLINE_GREEN =
  "bg-white hover:bg-[#EBF9EF] text-[#15803D] border border-[#16A34A] border-b-[3px] border-b-[#15803D] active:translate-y-[1px]";

// Green everywhere. Yellow ("highlight") is reserved for things that truly need attention.
const VARIANT_CLASSES: Record<Variant, string> = {
  emerald: SOLID_GREEN,
  gold: SOLID_GREEN,
  amber: SOLID_GREEN,
  sky: OUTLINE_GREEN,
  violet: OUTLINE_GREEN,
  danger: OUTLINE_GREEN,
  ghost:
    "bg-white hover:bg-[#F1F8F3] text-[#14261C] border border-[#CFE3D5] border-b-[3px] border-b-[#BCD6C4] active:translate-y-[1px]",
  highlight:
    "bg-[#FACC15] hover:bg-[#EAB308] text-[#14261C] border-b-[3px] border-[#CA8A04] active:translate-y-[1px]",
};

const SIZE_CLASSES: Record<Size, string> = {
  sm: "px-3.5 py-2 text-sm min-h-[38px]",
  md: "px-5 py-2.5 text-[15px] min-h-[46px]",
  lg: "px-6 py-3.5 text-base min-h-[52px]",
};

export function QButton({
  variant = "emerald",
  size = "md",
  fullWidth = false,
  className,
  disabled,
  children,
  ...rest
}: QButtonProps) {
  return (
    <button
      disabled={disabled}
      className={clsx(
        "inline-flex items-center justify-center gap-2 font-semibold rounded-2xl transition-all duration-150 select-none focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#16A34A] focus-visible:ring-offset-2",
        VARIANT_CLASSES[variant],
        SIZE_CLASSES[size],
        fullWidth && "w-full",
        disabled && "opacity-45 pointer-events-none",
        className
      )}
      {...rest}
    >
      {children}
    </button>
  );
}
