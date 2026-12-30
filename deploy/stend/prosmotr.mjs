// Просмотр на сервере сборки без выкладки: сначала dev-сервер Astro (или готовая папка dist), чего нет – файлы с живого сайта
// (картинки, шрифты). Только чтение и только 127.0.0.1.   node deploy/stend/prosmotr.mjs <порт> <порт dev | папка dist>
import { createServer } from 'node:http';
import { existsSync, readFileSync, statSync } from 'node:fs';
import { extname, join, normalize } from 'node:path';
const [port, from] = process.argv.slice(2);
const TYPES = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.webp': 'image/webp', '.svg': 'image/svg+xml' };
const file = (p) => { const f = join(from, normalize(p)); const g = existsSync(f) && statSync(f).isDirectory() ? join(f, 'index.html') : f; return existsSync(g) ? g : ''; };
createServer(async (req, res) => {
  req.url = req.url.replace(/^\/teyes-sibir-kod\//, '/'); // картинки меню записаны с адресом копии на Pages
  const url = new URL(req.url, 'http://x');
  const path = decodeURIComponent(url.pathname);
  if (path.startsWith('/assets/menu/megamenu')) { const f = join('menu', path.slice(13)); if (existsSync(f)) { res.setHeader('content-type', TYPES[extname(f)]); return res.end(readFileSync(f)); } }
  if (/^\d+$/.test(from)) {
    const r = await fetch(`http://127.0.0.1:${from}${req.url}`, { headers: { accept: req.headers.accept || '*/*' } }).catch(() => null);
    if (r && r.status !== 404) { res.writeHead(r.status, { 'content-type': r.headers.get('content-type') || 'text/plain' }); return res.end(Buffer.from(await r.arrayBuffer())); }
  } else { const f = file(path); if (f) { res.setHeader('content-type', TYPES[extname(f)] || 'application/octet-stream'); return res.end(readFileSync(f)); } }
  if (!/^\/(assets|img|video)\//.test(path)) { res.statusCode = 404; return res.end('нет страницы'); }
  const r = await fetch(`https://teyes-sibir.ru${req.url}`).catch(() => null);
  res.writeHead(r?.status || 502, { 'content-type': r?.headers.get('content-type') || 'text/plain' });
  res.end(r ? Buffer.from(await r.arrayBuffer()) : '');
}).listen(+port, '127.0.0.1');
