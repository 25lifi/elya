import {defineConfig} from 'vite';
import react from '@vitejs/plugin-react';
import {resolve} from 'node:path';
import {readdirSync, existsSync} from 'node:fs';
// One real, browsable site per folder in ./pages. Built into ../site/demos/<name>/ (shared code in ../site/demos/_app/).
// Only the sites listed here are built and shipped. The other folders in ./pages are the earlier stylized 3D versions:
// kept as source, not published (the published versions of those sites are the photo-based ones in ../site/demos).
const LIVE = ['burger'];
const pages = readdirSync('pages').filter((d) => LIVE.includes(d) && existsSync(`pages/${d}/index.html`));
export default defineConfig({
  root: 'pages', base: '/demos/', publicDir: false, plugins: [react()],
  resolve: {alias: {'@': resolve('src')}},
  build: {outDir: '../../site/demos', emptyOutDir: false, assetsDir: '_app', target: 'es2020', chunkSizeWarningLimit: 1200,
    // 'site-fx' is the motion layer of the main Élya site (smooth scroll, scroll choreography, 3D hero, live gallery).
    // It keeps a fixed file name because the main site's pages link to it; it shares the engine chunks with the demos.
    rollupOptions: {input: {...Object.fromEntries(pages.map((p) => [p, resolve('pages', p, 'index.html')])), 'site-fx': resolve('src/site/fx.jsx')},
      output: {entryFileNames: (c) => (c.name === 'site-fx' ? '_app/site-fx.js' : '_app/[name]-[hash].js')}}},
});
