import type { Config } from "tailwindcss";

const config: Config = {
  content: [
    "./src/pages/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/components/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/app/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    extend: {
      fontFamily: {
        display: ["var(--font-be-vietnam)", "Be Vietnam Pro", "system-ui", "sans-serif"],
        sans: ["var(--font-be-vietnam)", "Be Vietnam Pro", "system-ui", "sans-serif"],
      },
      colors: {
        qmath: {
          green: "#16A34A",
          greenDark: "#15803D",
          greenSoft: "#EBF9EF",
          gold: "#FACC15",
          goldDark: "#CA8A04",
          canvas: "#F7FBF8",
          ink: "#14261C",
        },
      },
      boxShadow: {
        tactile: "0 3px 0 0 rgba(20, 38, 28, 0.08)",
        card: "0 8px 24px -12px rgba(20, 38, 28, 0.08)",
      },
    },
  },
  plugins: [],
};

export default config;
