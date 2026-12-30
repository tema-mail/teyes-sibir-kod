import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { ACCESSORY_GROUPS, accessories, accessoryGroup, extras } from './accessories.ts';

const all = JSON.parse(readFileSync(new URL('../data/products.json', import.meta.url), 'utf8'));
const inShop = accessories(all) as { id: string; title: string; model: string }[];

test('в разделе есть всё, что назвал Артём', () => {
  for (const word of ['Камера заднего вида', 'парктроники', 'Видеорегистратор', 'микрофон', 'Датчики давления', '360', 'AHD раздельный DVR-блок'])
    assert.ok(inShop.some((p) => p.title.toLowerCase().includes(word.toLowerCase())), word);
  assert.ok(inShop.some((p) => p.id === '900000000001'), 'камеры 360 для CC4 Pro из старого раздела камер');
});

test('кабелей, рамок, пластин, матов, фильтров и климат-вставок нет', () => {
  const bad = inShop.filter((p) => /кабел|удлинител|рамк|frame|вставка|накладка|пластин|креплен|^маты|фильтр|climate|карта памяти/i.test(p.title));
  assert.deepEqual(bad.map((p) => p.title), []);
});

test('ничего не потеряно: раздел + дополнительное = все аксессуары, без пересечений', () => {
  const rest = extras(all) as { id: string }[];
  const ids = [...inShop, ...rest].map((p) => p.id);
  const was = all.filter((p: any) => p.section === 'accessories' || p.section === 'camera');
  assert.equal(new Set(ids).size, ids.length);
  assert.equal(ids.length, was.length);
});

test('каждый подраздел не пустой, у каждого товара есть тип для чипа', () => {
  ACCESSORY_GROUPS.forEach((g) => assert.ok(accessories(all, g.slug).length > 0, g.slug));
  assert.ok(inShop.every((p) => p.model));
});

test('комплект магнитолы – не аксессуар', () => {
  assert.equal(accessoryGroup({ id: '1', section: 'toyota', model: 'CC4', title: 'Штатная магнитола' }), null);
});
