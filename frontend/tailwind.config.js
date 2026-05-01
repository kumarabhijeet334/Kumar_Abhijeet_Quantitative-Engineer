/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,jsx}'],
  theme: {
    extend: {
      fontFamily: {
        display: ['"Playfair Display"', 'Georgia', 'serif'],
        body: ['"DM Sans"', 'system-ui', 'sans-serif'],
        mono: ['"JetBrains Mono"', 'monospace'],
      },
      colors: {
        ink: {
          950: '#0a0a0f',
          900: '#12121a',
          800: '#1a1a26',
          700: '#242433',
          600: '#2e2e44',
        },
        gold: {
          400: '#f0c060',
          500: '#e8aa30',
          600: '#c98f10',
        },
        cyan: {
          400: '#22d3ee',
          500: '#06b6d4',
        },
        rose: {
          400: '#fb7185',
          500: '#f43f5e',
        },
        emerald: {
          400: '#34d399',
          500: '#10b981',
        },
      },
    },
  },
  plugins: [],
}
