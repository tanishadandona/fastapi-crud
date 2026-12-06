import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// Requests to /api/* go to the FastAPI server, so the browser needs no CORS setup.
export default defineConfig({
  plugins: [react()],
  server: {
    proxy: {
      '/api': {
        target: 'http://localhost:8000',
        rewrite: (path) => path.replace(/^\/api/, ''),
      },
    },
  },
})
