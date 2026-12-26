import {defineConfig} from 'vite';
import react from '@vitejs/plugin-react';
import {dirname, resolve} from 'node:path';
import {fileURLToPath} from 'node:url';
const here = dirname(fileURLToPath(import.meta.url));
// The film stage of this brand. Built into ./stage and opened by core/shoot.cjs, one frame at a time.
export default defineConfig({
  root: resolve(here, 'stage-src'), base: './', publicDir: 'public', plugins: [react()],
  build: {outDir: resolve(here, 'stage'), emptyOutDir: true, target: 'es2020', chunkSizeWarningLimit: 3000},
});
