/** Token desain hasil slicing Figma (eyeframe). */
export default {
  content: ['./index.html', './src/**/*.{vue,ts}'],
  theme: {
    extend: {
      colors: {
        canvas: '#FAF9F6',
        sand: '#F3F2EE',
        stone: '#E8E6E0',
        line: '#E9E7E2',
        ink: '#0B0B0B',
        muted: '#6B6A66',
        brown: { DEFAULT: '#7A5A3F', dark: '#5E4430' },
        peach: '#FCD9BE',
        sage: '#DDE9D6',
        sageink: '#3E5B36',
        danger: '#B3261E',
      },
      fontFamily: {
        display: ['Newsreader', 'Georgia', 'serif'],
        sans: ['"Plus Jakarta Sans"', 'ui-sans-serif', 'system-ui', 'sans-serif'],
        mono: ['"IBM Plex Mono"', 'ui-monospace', 'monospace'],
      },
      boxShadow: { card: '0 1px 2px rgba(20,16,10,.04), 0 10px 28px rgba(20,16,10,.06)' },
    },
  },
  plugins: [],
}
