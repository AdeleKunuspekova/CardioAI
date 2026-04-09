/** @type {import('tailwindcss').Config} */
export default {
    content: [
        "./index.html",
        "./src/**/*.{js,ts,jsx,tsx}",
    ],
    theme: {
        extend: {
            colors: {
                'blood-red': '#74070E',
                'vanilla': '#F4E3B2',
                'drab-dark-brown': '#45462A',
                'cinereous': '#947268',
                'black-bean': '#310E10',
            },
        },
    },
    plugins: [],
}