/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  theme: {
    extend: {
      colors: {
        // "Amber phosphor terminal" palette — a nod to the amber/green CRT
        // monitors that older NOCs/SOCs actually ran on, rather than a
        // generic dark-mode-with-an-accent-color look.
        ink: {
          950: "#07080B",
          900: "#0A0C10",
          800: "#12151C",
          700: "#191D26",
          600: "#232830",
          500: "#343B47",
        },
        phosphor: {
          DEFAULT: "#E8A33D",
          bright: "#FFC670",
          dim: "#8A6428",
        },
        signal: {
          critical: "#E5484D",
          high: "#F0883E",
          medium: "#E8A33D",
          low: "#4C8DFF",
          info: "#3FB950",
        },
        mist: {
          100: "#E7E9ED",
          300: "#C2C7D1",
          500: "#7C8493",
          700: "#4B515C",
        },
      },
      fontFamily: {
        display: ["'Space Grotesk'", "sans-serif"],
        sans: ["'Inter'", "sans-serif"],
        mono: ["'IBM Plex Mono'", "monospace"],
      },
    },
  },
  plugins: [],
};
