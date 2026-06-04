/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  theme: {
    extend: {
      colors: {
        charcoal: { DEFAULT: "#1a1d23", light: "#252a33", dark: "#12141a" },
        electric: { DEFAULT: "#1e90ff", dim: "#0d6efd", glow: "#4da3ff" },
      },
      boxShadow: {
        glass: "0 8px 32px rgba(0, 0, 0, 0.37)",
      },
      backdropBlur: {
        glass: "12px",
      },
    },
  },
  plugins: [],
};
