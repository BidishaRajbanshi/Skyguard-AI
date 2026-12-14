/** @type {import('tailwindcss').Config} */
export default {
  darkMode: 'class',
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  theme: {
    extend: {
      colors: {
        navy: {
          950: '#050810',
          900: '#070b14',
          850: '#0b1220',
          800: '#0f1726',
          700: '#131c2e',
          600: '#1e293b',
        },
        slate: {
          800: '#1e293b',
          700: '#334155',
          600: '#475569',
          500: '#64748b',
          400: '#94a3b8',
          300: '#cbd5e1',
          100: '#f1f5f9',
        },
        accent: {
          cyan: '#22d3ee',
          violet: '#a78bfa',
          amber: '#f59e0b',
          rose: '#ef4444',
          emerald: '#22c55e',
        },
        border: 'rgba(31, 42, 68, 0.7)',
      },
      fontFamily: {
        sans: ['Inter', 'system-ui', 'sans-serif', 'ui-sans-serif'],
        mono: ['ui-monospace', 'SFMono-Regular', 'monospace'],
      },
      borderRadius: {
        xl: '12px',
        '2xl': '16px',
        '3xl': '20px',
      },
      boxShadow: {
        glass: '0 12px 32px rgba(0, 0, 0, 0.35), inset 0 1px 0 rgba(255, 255, 255, 0.04)',
        glow: '0 0 24px rgba(34, 211, 238, 0.12)',
        glowViolet: '0 0 24px rgba(167, 139, 250, 0.12)',
      },
      animation: {
        'fade-in': 'fadeIn 0.4s ease-out forwards',
        'slide-up': 'slideUp 0.4s ease-out forwards',
        'pulse-glow': 'pulseGlow 3s ease-in-out infinite',
      },
      keyframes: {
        fadeIn: {
          '0%': { opacity: '0', transform: 'translateY(8px)' },
          '100%': { opacity: '1', transform: 'translateY(0)' },
        },
        slideUp: {
          '0%': { opacity: '0', transform: 'translateY(12px)' },
          '100%': { opacity: '1', transform: 'translateY(0)' },
        },
        pulseGlow: {
          '0%, 100%': { boxShadow: '0 0 20px rgba(34, 211, 238, 0.08)' },
          '50%': { boxShadow: '0 0 40px rgba(34, 211, 238, 0.18)' },
        },
      },
    },
  },
  plugins: [],
}
