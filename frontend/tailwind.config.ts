import type { Config } from 'tailwindcss';
const config: Config = { content: ['./app/**/*.{js,ts,jsx,tsx}', './components/**/*.{js,ts,jsx,tsx}'], theme: { extend: { colors: { ink: '#101a31', brand: '#2463eb' }, boxShadow: { soft: '0 10px 35px rgba(15, 23, 42, .06)' } } }, plugins: [require('@tailwindcss/forms')] };
export default config;
