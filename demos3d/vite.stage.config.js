import {defineConfig} from 'vite';
import react from '@vitejs/plugin-react';
import {resolve} from 'node:path';
// The film stage used to shoot Élya's clips. Built into ../studio3/stage (studio only: it is not part of the public site).
export default defineConfig({
  root: 'stage', base: './', publicDir: false, plugins: [react()],
  resolve: {alias: {'@': resolve('src')}},
  build: {outDir: '../../studio3/stage', emptyOutDir: true, target: 'es2020', chunkSizeWarningLimit: 2000},
});
