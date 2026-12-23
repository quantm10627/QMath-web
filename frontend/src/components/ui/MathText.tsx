"use client";

import React, { useMemo } from "react";
import katex from "katex";
import { formatVnText } from "@/lib/vn-text";

interface MathTextProps {
  text: string;
  className?: string;
}

/**
 * Safely renders mixed Vietnamese text, **bold** / *italic*, newlines, and $...$ / $$...$$ KaTeX math.
 * - Automatically wraps Vietnamese decimal commas (e.g. `1,2` -> `1{,}2`) so KaTeX renders tight decimal spacing.
 * - Renders numerals 25% larger and crisper for Grade 5 legibility.
 * - Prevents XSS by never passing raw HTML outside KaTeX math spans.
 */
function normalizeVietnameseLatex(expr: string): string {
  // Turn "1,2" or "33,6" into "1{,}2" so KaTeX doesn't add list-comma spacing after ","
  return expr.replace(/(\d),(\d)/g, "$1{,}$2");
}

export function MathText({ text, className = "" }: MathTextProps) {
  const nodes = useMemo(() => {
    const raw = String(text || "");
    const tokens = raw.split(/(\$\$[\s\S]+?\$\$|\$[^$\n]+?\$)/g);

    return tokens.map((token, idx) => {
      if (token.startsWith("$$") && token.endsWith("$$") && token.length > 4) {
        const expr = normalizeVietnameseLatex(token.slice(2, -2));
        try {
          const html = katex.renderToString(expr, { displayMode: true, throwOnError: false });
          return (
            <span
              key={idx}
              className="qmath-formula block my-1.5"
              dangerouslySetInnerHTML={{ __html: html }}
            />
          );
        } catch {
          return <code key={idx}>{expr}</code>;
        }
      }
      if (token.startsWith("$") && token.endsWith("$") && token.length > 2) {
        const expr = normalizeVietnameseLatex(token.slice(1, -1));
        try {
          const html = katex.renderToString(expr, { displayMode: false, throwOnError: false });
          return (
            <span
              key={idx}
              className="qmath-formula inline-block align-baseline mx-0.5"
              dangerouslySetInnerHTML={{ __html: html }}
            />
          );
        } catch {
          return <code key={idx}>{expr}</code>;
        }
      }
      return <React.Fragment key={idx}>{renderInlineMarkdown(token)}</React.Fragment>;
    });
  }, [text]);

  return <span className={className}>{nodes}</span>;
}

function renderInlineMarkdown(segment: string): React.ReactNode[] {
  const lines = segment.split("\n");
  const output: React.ReactNode[] = [];
  lines.forEach((line, lineIdx) => {
    if (lineIdx > 0) output.push(<br key={`br-${lineIdx}`} />);
    const parts = line.split(/(\*\*[^*]+\*\*|\*[^*]+\*|`[^`]+`)/g);
    parts.forEach((part, pIdx) => {
      const k = `${lineIdx}-${pIdx}`;
      if (part.startsWith("**") && part.endsWith("**") && part.length > 4) {
        output.push(
          <strong key={k} className="font-semibold text-[#18221D]">
            {formatVnText(part.slice(2, -2))}
          </strong>
        );
      } else if (part.startsWith("*") && part.endsWith("*") && part.length > 2) {
        output.push(
          <em key={k} className="italic">
            {formatVnText(part.slice(1, -1))}
          </em>
        );
      } else if (part.startsWith("`") && part.endsWith("`") && part.length > 2) {
        output.push(
          <code key={k} className="px-1.5 py-0.5 rounded-md bg-emerald-50 text-emerald-800 text-[0.92em] font-semibold">
            {part.slice(1, -1)}
          </code>
        );
      } else {
        output.push(<React.Fragment key={k}>{formatVnText(part)}</React.Fragment>);
      }
    });
  });
  return output;
}
