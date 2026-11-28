/** Configuração do Tailwind — o CSS final é gerado por `python3 tools/build.py`. */
module.exports = {
  content: ['./src/**/*.j2', './src/js/**/*.js'],
  theme: {
    extend: {
      fontFamily: {
        sans: ['"DM Sans"', '"DM Sans Fallback"', 'ui-sans-serif', 'system-ui', '-apple-system', '"Segoe UI"', 'Roboto', '"Helvetica Neue"', 'Arial', 'sans-serif'],
        serif: ['Fraunces', '"Fraunces Fallback"', 'Georgia', '"Times New Roman"', 'serif'],
      },
      colors: {
        navy: '#2C3A66',
        cream: '#F7F4EE',
        terra: '#9A5B34',
        line: '#E7E1D7',
        ink: '#24304A',
        muted: '#5A6377',
      },
    },
  },
  plugins: [],
};
