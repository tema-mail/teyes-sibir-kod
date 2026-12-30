import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { catalogTree, slugsOf, menuPath, slugOfPath } from './adminCatalogs.ts';

const menu = [
  { title: 'Магнитолы Teyes', href: '/teyes-sibir-kod/store/catalog_teyes/' },
  { title: 'Комплекты Teyes', href: '/teyes-sibir-kod/store/catalog/', groups: [
    { name: 'Япония', items: [{ name: 'Toyota', href: '/teyes-sibir-kod/store/catalog/toyota/' }] },
    { name: 'США', items: [{ name: 'Acura', href: '/teyes-sibir-kod/store/catalog/acura/' }] }] },
  { title: 'Камеры Teyes', href: '/teyes-sibir-kod/store/camera/', groups: [{ name: 'Камеры', items: [
    { name: 'Камеры Teyes', href: '/teyes-sibir-kod/store/camera/' }, { name: 'Омыватели камер', href: '/teyes-sibir-kod/store/camera_washers/' }] }] },
  { title: 'Автозвук', href: '/teyes-sibir-kod/store/autosound/' },
];
const data = [
  { slug: 'teyes', name: 'Магнитолы' }, { slug: 'catalog', name: 'Комплекты' }, { slug: 'camera', name: 'Камеры' },
  { slug: 'toyota', name: 'Toyota', country: 'Япония' }, { slug: 'luxgen', name: 'Luxgen', country: 'Другие' },
  { slug: 'accessories', name: 'Доп. оборудование' },
];

test('порядок как на сайте, пустые каталоги на месте', () => {
  const t = catalogTree(menu, data);
  assert.deepEqual(t.map((n) => n.name), ['Магнитолы Teyes', 'Комплекты Teyes', 'Камеры Teyes', 'Автозвук', 'Доп. оборудование']);
  assert.equal(t[3].slug, 'autosound');
  assert.equal(t[0].slug, 'teyes');
});

test('у «Комплектов» своего раздела нет, внутри марки по алфавиту, марка вне меню и «Без марки»', () => {
  const kits = catalogTree(menu, data)[1];
  assert.equal(kits.slug, undefined);
  assert.deepEqual(kits.children!.map((n) => n.name), ['Acura', 'Toyota', 'Luxgen', 'Без марки']);
  assert.deepEqual(slugsOf(kits), ['acura', 'toyota', 'luxgen', 'catalog']);
});

test('«Камеры» – свой раздел и Омыватели внутри, без дубля', () => {
  const cam = catalogTree(menu, data)[2];
  assert.equal(cam.slug, 'camera');
  assert.deepEqual(cam.children!.map((n) => n.slug), ['camera_washers']);
});

test('адреса меню', () => {
  assert.equal(menuPath('/teyes-sibir-kod/store/catalog/kia/'), '/store/catalog/kia');
  assert.equal(slugOfPath('/store/catalog_teyes'), 'teyes');
  assert.equal(slugOfPath('/store/catalog'), undefined);
});

test('на настоящих данных: каждый раздел товаров ровно в одном месте, все каталоги меню есть', () => {
  const m = JSON.parse(readFileSync(new URL('../../../data/menu.json', import.meta.url), 'utf8')).menus.store.sections;
  const secs = JSON.parse(readFileSync(new URL('../data/catalog.json', import.meta.url), 'utf8')).sections;
  const t = catalogTree(m, secs);
  const all = t.flatMap(slugsOf);
  assert.equal(new Set(all).size, all.length);
  for (const s of secs) assert.ok(all.includes(s.slug), s.slug);
  for (const s of ['autosound', 'accessories', 'signaling', 'action', 'camera_washers']) assert.ok(all.includes(s), s);
  assert.equal(t.find((n) => n.slug === 'accessories')?.key, '/store/accessories'); // снят с меню 30.12.2026, товары в админке остались
});
