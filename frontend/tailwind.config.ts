import type { Config } from "tailwindcss";

const config: Config = {
  darkMode: "class",
  content: [
    "./app/**/*.{ts,tsx}",
    "./components/**/*.{ts,tsx}",
    "./features/**/*.{ts,tsx}",
    "./lib/**/*.{ts,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        // Official SmartHire Soft Forest Brand Tokens (theme-aware via CSS vars)
        forest: "rgb(var(--rgb-forest) / <alpha-value>)",
        evergreen: "rgb(var(--rgb-evergreen) / <alpha-value>)",
        ivory: "rgb(var(--rgb-ivory) / <alpha-value>)",
        sage: "rgb(var(--rgb-sage) / <alpha-value>)",
        "light-sage": "rgb(var(--rgb-light-sage) / <alpha-value>)",
        brass: "rgb(var(--rgb-brass) / <alpha-value>)",
        "soft-forest": "rgb(var(--rgb-bg) / <alpha-value>)",
        "soft-surface": "rgb(var(--rgb-surface) / <alpha-value>)",
        "soft-card": "rgb(var(--rgb-surface-card) / <alpha-value>)",
        "soft-elevated": "rgb(var(--rgb-surface-elevated) / <alpha-value>)",
        "soft-green": "rgb(var(--rgb-surface-soft) / <alpha-value>)",
        "hover-surface": "rgb(var(--rgb-hover) / <alpha-value>)",
        "focus-ring": "rgb(var(--rgb-focus) / <alpha-value>)",
        border: "rgb(var(--rgb-border) / <alpha-value>)",
        semantic: {
          success: "rgb(var(--rgb-success) / <alpha-value>)",
          warning: "rgb(var(--rgb-warning) / <alpha-value>)",
          error: "rgb(var(--rgb-error) / <alpha-value>)",
          info: "rgb(var(--rgb-info) / <alpha-value>)",
        },
        // Primary brand scale anchored on Forest Green (#173B32) / Dark Sage Action (#6D9C82)
        brand: {
          50: "rgb(var(--rgb-surface-soft) / <alpha-value>)",
          100: "#DCE5DA",
          200: "#BFCFC0",
          300: "#A8B8A7",
          400: "#6D9C82",
          500: "#2E6A56",
          600: "rgb(var(--rgb-brand-action) / <alpha-value>)",
          700: "rgb(var(--rgb-brand-hover) / <alpha-value>)",
          800: "#0C211C",
          900: "#091814",
        },
        // Theme-aware neutral scale anchored on Soft Forest (#EAEFE8) & Primary Text (#172923)
        ink: {
          50: "rgb(var(--rgb-bg) / <alpha-value>)",
          100: "rgb(var(--rgb-hover) / <alpha-value>)",
          200: "rgb(var(--rgb-border) / <alpha-value>)",
          300: "rgb(var(--rgb-border-strong) / <alpha-value>)",
          400: "rgb(var(--rgb-text-muted) / <alpha-value>)",
          500: "rgb(var(--rgb-text-muted) / <alpha-value>)",
          600: "rgb(var(--rgb-text-secondary) / <alpha-value>)",
          700: "rgb(var(--rgb-text-secondary) / <alpha-value>)",
          800: "rgb(var(--rgb-text-primary) / <alpha-value>)",
          900: "rgb(var(--rgb-text-primary) / <alpha-value>)",
        },
      },
      fontFamily: {
        sans: [
          '"Plus Jakarta Sans"',
          "Inter",
          "system-ui",
          "-apple-system",
          "BlinkMacSystemFont",
          '"Segoe UI"',
          "Roboto",
          "sans-serif",
        ],
      },
      borderRadius: {
        btn: "12px",
        input: "14px",
        card: "20px",
        panel: "24px",
      },
      boxShadow: {
        "raised-sm": "var(--shadow-raised-sm)",
        raised: "var(--shadow-raised)",
        "raised-lg": "var(--shadow-raised-lg)",
        inset: "var(--shadow-inset)",
        soft: "var(--shadow-soft)",
        pressed: "var(--shadow-pressed)",
        popover: "var(--shadow-popover)",
      },
    },
  },
  plugins: [],
};

export default config;
