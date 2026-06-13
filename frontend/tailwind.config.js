/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        macDark: '#000000',
        macGray: '#1C1C1E',
        macCard: '#2C2C2E',
        macBlue: '#0A84FF',
        macGreen: '#32D74B',
        macRed: '#FF453A',
        macOrange: '#FF9F0A',
        macTextSecondary: '#8E8E93',
      }
    },
  },
  plugins: [],
}
