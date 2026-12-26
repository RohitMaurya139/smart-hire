import type { Config } from "tailwindcss";

const config: Config = {
  content: [
    "./app/**/*.{ts,tsx}",
    "./components/**/*.{ts,tsx}",
    "./features/**/*.{ts,tsx}",
    "./lib/**/*.{ts,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        // Official SmartHire Brand Tokens
        forest: "#173B32",
        evergreen: "#102B25",
        ivory: "#F5F1E8",
        sage: "#A8B8A7",
        brass: "#B79A62",
        "soft-green": "#EAF0E9",
        "hover-surface": "#EDF2EC",
        "focus-ring": "#6D9C82",
        semantic: {
          success: "#27835D",
          warning: "#C58A36",
          error: "#C75A55",
          info: "#4779A8",
        },
        // Primary brand scale anchored on Forest Green (#173B32) & Deep Evergreen (#102B25)
        brand: {
          50: "#EAF0E9",
          100: "#DCE6DB",
          200: "#BFCFC0",
          300: "#A8B8A7",
          400: "#6D9C82",
          500: "#245447",
          600: "#173B32",
          700: "#102B25",
          800: "#0C211C",
          900: "#091814",
        },
        // Neutral scale anchored on Warm Ivory (#F5F1E8) & Deep Green-Charcoal (#172923)
        ink: {
          50: "#F5F1E8",
          100: "#EDF2EC",
          200: "#E1E6DF",
          300: "#CED5CC",
          400: "#89948D",
          500: "#63716A",
          600: "#495750",
          700: "#2F3E37",
          800: "#173B32",
          900: "#172923",
        },
      },
      fontFamily: {
        sans: [
          "Inter",
          "system-ui",
          "-apple-system",
          "BlinkMacSystemFont",
          "Segoe UI",
          "Roboto",
          "sans-serif",
        ],
      },
    },
  },
  plugins: [],
};

export default config;
