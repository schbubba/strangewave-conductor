/// <reference types="vitest" />

import legacy from '@vitejs/plugin-legacy'
import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'
import fs from 'fs';

// https://vitejs.dev/config/
export default defineConfig({
  server: {
    host: true,
    port: 8100,
    https: {
      key: fs.readFileSync('./.ionic/ssl/api.privkey.pem'),
      cert: fs.readFileSync('./.ionic/ssl/api.cert.pem'),
    }
  },
  plugins: [
    react(),
    legacy()
  ],
  build: {
    sourcemap: true
  },
  test: {
    globals: true,
    environment: 'jsdom',
    setupFiles: './src/setupTests.ts',
  }
})
