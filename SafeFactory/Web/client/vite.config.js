import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import { existsSync } from 'node:fs'
import { fileURLToPath } from 'node:url'
const project = existsSync(fileURLToPath(new URL('../game-build.txt', import.meta.url)))
const api = 'http://127.0.0.1:' + (project ? '8788' : '8790')
export default defineConfig({
  plugins: [vue()],
  server: { host: '127.0.0.1', port:5173, strictPort:true, proxy: { '/api':api, '/media':api } },
  build: { outDir: project ? 'dist3d' : 'dist', sourcemap: false, assetsInlineLimit: 1024 }
})