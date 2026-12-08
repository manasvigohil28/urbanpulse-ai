import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import path from 'path'
import { fileURLToPath } from 'url'

const __dirname = path.dirname(fileURLToPath(import.meta.url))

export default defineConfig({
  plugins: [react()],
  server: {
    port: 3000,
    open: true,
  },
  resolve: {
    alias: {
      '@':            path.resolve(__dirname, './src'),
      '@components':  path.resolve(__dirname, './src/components'),
      '@pages':       path.resolve(__dirname, './src/pages'),
      '@features':    path.resolve(__dirname, './src/features'),
      '@layouts':     path.resolve(__dirname, './src/layouts'),
      '@routes':      path.resolve(__dirname, './src/routes'),
      '@services':    path.resolve(__dirname, './src/services'),
      '@hooks':       path.resolve(__dirname, './src/hooks'),
      '@context':     path.resolve(__dirname, './src/context'),
      '@constants':   path.resolve(__dirname, './src/constants'),
      '@config':      path.resolve(__dirname, './src/config'),
      '@data':        path.resolve(__dirname, './src/data'),
      '@styles':      path.resolve(__dirname, './src/styles'),
      '@utils':       path.resolve(__dirname, './src/utils'),
      '@types':       path.resolve(__dirname, './src/types'),
      '@assets':      path.resolve(__dirname, './src/assets'),
    },
  },
})
