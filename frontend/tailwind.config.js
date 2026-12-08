/** @type {import('tailwindcss').Config} */
export default {
  darkMode: ['class'],
  content: [
    './index.html',
    './src/**/*.{js,ts,jsx,tsx}',
  ],
  theme: {
    extend: {
      colors: {
        // Brand — Electric Blue (Optional fallback)
        primary: {
          400: '#00E5FF', // Map to cyan to ensure we use the right colors
          500: '#00B8CC',
          DEFAULT: '#00E5FF',
        },
        // AI/Intelligence — Cyan
        secondary: {
          400: '#00E5FF',
          500: '#00B8CC',
          DEFAULT: '#00E5FF',
        },
        // Simulation / AI Core — Purple
        accent: {
          400: '#A78BFA',
          500: '#8B5CF6',
          DEFAULT: '#8B5CF6',
        },
        // Status Colors
        success: { DEFAULT: '#10B981' },
        warning: { DEFAULT: '#F59E0B' },
        danger:  { DEFAULT: '#EF4444' },
        // Backgrounds (Mission Control Dark)
        bg: {
          base:     '#050816',
          subtle:   '#0A0F1E',
          elevated: '#101828',
          raised:   '#162032',
          overlay:  '#1C273C',
        },
        // Borders
        border: {
          muted:    'rgba(255,255,255,0.03)',
          default:  'rgba(255,255,255,0.08)',
          emphasis: 'rgba(255,255,255,0.15)',
        },
        // Text
        text: {
          primary:   '#F8FAFC',
          secondary: '#94A3B8',
          tertiary:  '#64748B',
          accent:    '#00E5FF',
          ai:        '#8B5CF6',
        },
      },
      fontFamily: {
        sans:    ['Inter', 'system-ui', 'sans-serif'],
        display: ['Syne', 'Inter', 'sans-serif'],
        mono:    ['IBM Plex Mono', 'Fira Code', 'monospace'],
      },
      fontSize: {
        'display-xl': ['3rem',   { lineHeight: '3.5rem',  fontWeight: '300', letterSpacing: '-0.02em' }],
        'display-l':  ['2.25rem',{ lineHeight: '2.75rem', fontWeight: '400', letterSpacing: '-0.02em' }],
        'heading-1':  ['1.5rem', { lineHeight: '2rem',    fontWeight: '400', letterSpacing: '-0.01em' }],
        'heading-2':  ['1.25rem',{ lineHeight: '1.75rem', fontWeight: '400' }],
        'heading-3':  ['1rem',   { lineHeight: '1.5rem',  fontWeight: '500' }],
        'body-l':     ['1rem',   { lineHeight: '1.5rem',  fontWeight: '300' }],
        'body-m':     ['0.875rem',{lineHeight: '1.25rem', fontWeight: '300' }],
        'body-s':     ['0.75rem',{ lineHeight: '1rem',    fontWeight: '300' }],
        'label':      ['0.65rem',{ lineHeight: '1rem',    fontWeight: '500', letterSpacing: '0.08em', textTransform: 'uppercase' }],
        'mono-data':  ['0.8125rem',{lineHeight: '1rem',   fontWeight: '400' }],
      },
      spacing: {
        'xs':  '4px',
        'sm':  '8px',
        'md':  '12px',
        'lg':  '16px',
        'xl':  '24px',
        '2xl': '32px',
        '3xl': '48px',
        '4xl': '64px',
        '5xl': '96px',
      },
      borderRadius: {
        'sm':   '2px', // Sharper corners for enterprise feel
        'md':   '4px',
        'lg':   '8px',
        'xl':   '12px',
        '2xl':  '16px',
        'full': '9999px',
        DEFAULT: '4px',
      },
      boxShadow: {
        'el-1': '0 1px 2px rgba(0,0,0,0.4)',
        'el-2': '0 4px 8px rgba(0,0,0,0.5)',
        'el-3': '0 8px 16px rgba(0,0,0,0.6)',
        'el-4': '0 16px 32px rgba(0,0,0,0.7)',
        'glow-cyan':   '0 0 15px rgba(0,229,255,0.25)',
        'glow-purple': '0 0 15px rgba(139,92,246,0.25)',
        'glow-red':    '0 0 15px rgba(239,68,68,0.25)',
        'glow-green':  '0 0 15px rgba(16,185,129,0.25)',
        'glow-amber':  '0 0 15px rgba(245,158,11,0.25)',
        'focus-ring':  '0 0 0 2px rgba(0,229,255,0.25)',
        'inner-light': 'inset 0 1px 0 0 rgba(255, 255, 255, 0.05)',
      },
      animation: {
        'pulse-slow':    'pulse 3s cubic-bezier(0.4, 0, 0.6, 1) infinite',
        'pulse-fast':    'pulse 1.5s cubic-bezier(0.4, 0, 0.6, 1) infinite',
        'spin-slow':     'spin 4s linear infinite',
        'fade-in':       'fadeIn 0.4s ease-out forwards',
        'slide-in-right':'slideInRight 0.4s cubic-bezier(0,0,0.2,1) forwards',
        'slide-in-left': 'slideInLeft 0.4s cubic-bezier(0,0,0.2,1) forwards',
        'slide-up':      'slideUp 0.4s cubic-bezier(0,0,0.2,1) forwards',
        'scale-in':      'scaleIn 0.3s cubic-bezier(0.34,1.56,0.64,1) forwards',
        'shimmer':       'shimmer 2.5s linear infinite',
        'orbit':         'orbit 4s linear infinite',
        'count-up':      'countUp 0.8s cubic-bezier(0,0,0.2,1) forwards',
        'radar-scan':    'radarScan 2s linear infinite',
        'data-stream':   'dataStream 1s linear infinite',
      },
      keyframes: {
        fadeIn: {
          from: { opacity: '0' },
          to:   { opacity: '1' },
        },
        slideInRight: {
          from: { transform: 'translateX(30px)', opacity: '0' },
          to:   { transform: 'translateX(0)', opacity: '1' },
        },
        slideInLeft: {
          from: { transform: 'translateX(-30px)', opacity: '0' },
          to:   { transform: 'translateX(0)', opacity: '1' },
        },
        slideUp: {
          from: { transform: 'translateY(20px)', opacity: '0' },
          to:   { transform: 'translateY(0)', opacity: '1' },
        },
        scaleIn: {
          from: { transform: 'scale(0.95)', opacity: '0' },
          to:   { transform: 'scale(1)', opacity: '1' },
        },
        shimmer: {
          '0%':   { backgroundPosition: '-1000px 0' },
          '100%': { backgroundPosition: '1000px 0' },
        },
        orbit: {
          from: { transform: 'rotate(0deg) translateX(12px) rotate(0deg)' },
          to:   { transform: 'rotate(360deg) translateX(12px) rotate(-360deg)' },
        },
        countUp: {
          from: { opacity: '0', transform: 'translateY(4px)' },
          to:   { opacity: '1', transform: 'translateY(0)' },
        },
        radarScan: {
          from: { transform: 'rotate(0deg)' },
          to:   { transform: 'rotate(360deg)' },
        },
        dataStream: {
          from: { backgroundPosition: '0 0' },
          to:   { backgroundPosition: '0 20px' },
        },
      },
      backgroundImage: {
        'grid-pattern': `
          linear-gradient(rgba(255,255,255,0.02) 1px, transparent 1px),
          linear-gradient(90deg, rgba(255,255,255,0.02) 1px, transparent 1px)
        `,
        'gradient-radial': 'radial-gradient(var(--tw-gradient-stops))',
        'shimmer-gradient': 'linear-gradient(90deg, transparent 0%, rgba(255,255,255,0.03) 50%, transparent 100%)',
        'scan-line': 'linear-gradient(to bottom, transparent 50%, rgba(255,255,255,0.05) 51%, transparent 51%)',
      },
      backgroundSize: {
        'grid': '40px 40px',
        'scan-line': '100% 4px',
      },
    },
  },
  plugins: [],
}
