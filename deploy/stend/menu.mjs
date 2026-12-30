// Мега-меню стенда: данные data/menu.json + src/menu, адреса – от корня (как у боевой сборки scripts/boevaya.py).
//   node deploy/stend/menu.mjs <куда>/assets/menu
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
const root = new URL('../../', import.meta.url);
const read = (f) => readFileSync(new URL(f, root), 'utf8').replaceAll('/teyes-sibir-kod/', '/');
const out = process.argv[2];
mkdirSync(out, { recursive: true });
writeFileSync(`${out}/megamenu.js`, `window.TSB_MENU = ${read('data/menu.json')};\n${read('src/menu/megamenu.js')}`);
writeFileSync(`${out}/megamenu.css`, read('src/menu/megamenu.css'));
