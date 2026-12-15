// Разовый перевод адресов всех карточек на ЧПУ (Артём 15.12.2026). Запуск из site/:
//   node --experimental-strip-types scripts/chpu-migrate.ts
// Пишет products.json в том же виде, что админка (productsText): строка на товар.
import { readFileSync, writeFileSync } from 'node:fs';
import { productPath, sectionPrefix } from '../src/lib/chpu.ts';

const FILE = new URL('../src/data/products.json', import.meta.url);
const items: { id: string; path: string; section: string; title: string }[] = JSON.parse(readFileSync(FILE, 'utf8'));
const taken = new Set<string>();
let moved = 0, suffixed = 0;
for (const p of items) {
  if (!p.path.includes('/tproduct/')) { taken.add(p.path); continue; } // уже ЧПУ – не трогаем
  const next = productPath(sectionPrefix(p.section), p.title, taken);
  if (/-\d+$/.test(next) && !/-\d+$/.test(productPath(sectionPrefix(p.section), p.title, new Set()))) suffixed++;
  taken.add(next);
  p.path = next;
  moved++;
}
writeFileSync(FILE, `[\n${items.map((p) => JSON.stringify(p)).join(',\n')}\n]\n`);
console.log(`адресов изменено: ${moved}, с суффиксом -2…: ${suffixed}, всего товаров: ${items.length}`);
