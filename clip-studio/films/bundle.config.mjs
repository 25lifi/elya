// Bundles the scene of the clip folder it is run from, with three.js from demos3d (npm install there first). Used by m06/bundle.sh and m07/bundle.sh.
import { fileURLToPath } from 'node:url';
export default {
  input: 'src/scene.js', output: { format: 'iife', file: 'scene.js' },
  resolve: { modules: [fileURLToPath(new URL('../../demos3d/node_modules', import.meta.url))] },
};
