/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  darkMode: 'class',
  theme: {
    extend: {
      colors: {
        // Dark Mode Colors
        darkBg: '#0f0f0f',
        sidebarDark: '#1a1a1a',
        chatDark: '#111111',
        botBubble: '#1e1e1e',
        // Light Mode Colors
        lightBg: '#f8fafc',
        sidebarLight: '#ffffff',
        chatLight: '#f1f5f9',
        // Common Accents
        userBubble: '#2563eb',
        accentCustom: '#3b82f6',
      },
      keyframes: {
        fadeInUp: {
          '0%': { opacity: '0', transform: 'translateY(10px)' },
          '100%': { opacity: '1', transform: 'translateY(0)' },
        },
        slideInLeft: {
          '0%': { opacity: '0', transform: 'translateX(-20px)' },
          '100%': { opacity: '1', transform: 'translateX(0)' },
        },
        'pulse-dot': {
          '0%, 100%': { transform: 'scale(0.8)', opacity: '0.5' },
          '50%': { transform: 'scale(1.2)', opacity: '1' },
        }
      },
      animation: {
        fadeInUp: 'fadeInUp 0.3s ease-out forwards',
        slideInLeft: 'slideInLeft 0.3s cubic-bezier(0.16, 1, 0.3, 1) forwards',
        'pulse-dot': 'pulse-dot 1.4s infinite ease-in-out',
      }
    },
  },
  plugins: [
    require('@tailwindcss/typography'),
  ],
}
