import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

export default defineConfig({
  plugins: [vue()],
  server: {
    port: 5176,
    proxy: {
      // 差评检测后端 (backend/toxic_agent.py  →  :8766)
      '/api/ai': {
        target: 'http://localhost:8766',
        changeOrigin: true,
        rewrite: path => path.replace(/^\/api\/ai/, ''),
      },
    },
  },
})
