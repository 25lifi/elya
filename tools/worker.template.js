// elyaweb static file server (Cloudflare Pages advanced mode). Files live in KV (binding SITE) by content hash.
const M = __MANIFEST__, T = __TYPES__;
const SEC = {'X-Content-Type-Options':'nosniff','Referrer-Policy':'strict-origin-when-cross-origin','Permissions-Policy':'camera=(), microphone=(), geolocation=(), payment=(), usb=()','Strict-Transport-Security':'max-age=31536000',
  'Content-Security-Policy':"default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; img-src 'self' data: blob:; media-src 'self'; font-src 'self'; connect-src 'self'; frame-src 'self'; frame-ancestors 'self'; base-uri 'self'; form-action 'none'; object-src 'none'; upgrade-insecure-requests"};
function find(p){
  if (M[p]) return p;
  if (p.endsWith('/') && M[p + 'index.html']) return p + 'index.html';
  if (M[p + '.html']) return p + '.html';
  if (M[p + '/index.html']) return 'redirect';
  return null;
}
export default { async fetch(req, env){
  const u = new URL(req.url); let p = decodeURIComponent(u.pathname);
  if (req.method !== 'GET' && req.method !== 'HEAD') return new Response('Method not allowed', {status:405});
  if (p.includes('..')) return new Response('Bad request', {status:400});
  let f = find(p), status = 200;
  if (f === 'redirect') return Response.redirect(u.origin + p + '/' + u.search, 301);
  if (!f){ f = '/404.html'; status = 404; }
  const h = M[f], etag = `"${h}"`;
  const ext = f.slice(f.lastIndexOf('.')); const headers = new Headers(SEC);
  headers.set('Content-Type', T[ext] || 'application/octet-stream'); headers.set('ETag', etag);
  if (ext === '.html') headers.set('Cache-Control', 'public, max-age=0, must-revalidate');
  else if (f.startsWith('/assets/fonts/') || f.startsWith('/demos/_fonts/') || /^\/demos\/_app\/.+-[\w-]{8}\.(js|css)$/.test(f)) headers.set('Cache-Control', 'public, max-age=31536000, immutable');   // fonts and hash-named bundles never change
  else headers.set('Cache-Control', 'public, max-age=86400');
  if (f.startsWith('/demos/') || f.startsWith('/404')) headers.set('X-Robots-Tag', 'noindex');
  if (f.startsWith('/marketing/')) headers.set('X-Robots-Tag', 'noindex, nofollow');
  if (/^[a-z0-9-]+\.elyaweb-studio\.pages\.dev$/.test(u.hostname)) headers.set('X-Robots-Tag', 'noindex, nofollow');   // review copies stay out of search
  if (status === 200 && req.headers.get('If-None-Match') === etag) return new Response(null, {status:304, headers});
  const body = await env.SITE.get(h, {type:'arrayBuffer', cacheTtl: 3600});
  if (!body) return new Response('Not found', {status:404});
  return new Response(req.method === 'HEAD' ? null : body, {status, headers});
}};
