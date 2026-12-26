import {loadFont} from '@remotion/fonts';
import {staticFile} from 'remotion';
const W = [400, 500, 600, 700] as const;
export const fontsReady = Promise.all([
  ...W.flatMap((w) => [
    loadFont({family: 'Plex', url: staticFile(`fonts/ibm-plex-sans-arabic-arabic-${w}-normal.woff2`), weight: String(w), unicodeRange: 'U+0600-06FF,U+0750-077F,U+FB50-FDFF,U+FE70-FEFF,U+200C-200E,U+060C,U+061F'}),
    loadFont({family: 'Plex', url: staticFile(`fonts/ibm-plex-sans-arabic-latin-${w}-normal.woff2`), weight: String(w), unicodeRange: 'U+0000-00FF,U+2000-206F,U+20AC,U+2190-21FF'}),
  ]),
  loadFont({family: 'Corm', url: staticFile('fonts/cormorant-garamond-latin-600-normal.woff2'), weight: '600'}),
]);
