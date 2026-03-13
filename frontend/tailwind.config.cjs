module.exports = {
    content: [
        "./index.html",
        "./src/**/*.{js,ts,jsx,tsx}",
    ],
    theme: {
        extend: {
            colors: {
                obsidian: '#020617',
                glass: 'rgba(15, 23, 42, 0.4)',
                'glass-bright': 'rgba(30, 41, 59, 0.6)',
                holo: '#38bdf8',
                nebula: '#f472b6',
                starlight: '#f8fafc',
                ink: '#1A1A1A',
                paper: '#FAF9F6',
                sand: '#E5E1DA',
                gold: '#8B7E74',
            },
            fontFamily: {
                display: ['Cormorant Garamond', 'serif'],
                accent: ['Montserrat', 'sans-serif'],
                main: ['Inter', 'sans-serif'],
                mono: ['Space Grotesk', 'monospace'],
            },
            backdropBlur: {
                '24px': '24px',
            }
        },
    },
    plugins: [],
}
