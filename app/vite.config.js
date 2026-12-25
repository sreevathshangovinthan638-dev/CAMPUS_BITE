import tailwind from "@tailwindcss/vite";
export default {
  plugins: [tailwind()],
  server: { port: 5175, proxy: { "/api": "http://127.0.0.1:8002" } },
};
