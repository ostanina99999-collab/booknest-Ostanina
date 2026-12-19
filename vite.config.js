import { defineConfig, loadEnv } from 'vite';

export default defineConfig(({ mode }) => {
  const env = loadEnv(mode, process.cwd(), '');
  // Запросы /api уходят на backend, для браузера origin один — CORS не нужен
  const proxy = { '/api': { target: env.API_TARGET || 'http://localhost:8001', changeOrigin: true } };
  const server = { port: Number(env.WEB_PORT || 5173), strictPort: true, proxy };
  return {
    server: { ...server, watch: { ignored: ['**/backend/**'] } },
    preview: server,
    optimizeDeps: { entries: ['*.html'] },
    build: { rollupOptions: { input: ['index.html', 'book.html', 'loan.html', 'login.html', 'manage.html'] } },
    test: { environment: 'jsdom', include: ['tests/**/*.test.js'], environmentOptions: { jsdom: { url: 'http://localhost/' } } },
  };
});
