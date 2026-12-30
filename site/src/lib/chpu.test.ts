import { test } from 'node:test';
import assert from 'node:assert/strict';
import { productSlug, productPath, sectionPrefix, SLUG_MAX } from './chpu.ts';

test('магнитола: без «Штатная магнитола», модель + машина + годы', () => {
  assert.equal(productSlug('Штатная магнитола Teyes CC3L Dacia Duster 2010 - 2017'), 'teyes-cc3l-dacia-duster-2010-2017');
  assert.equal(productSlug('Teyes CC4 Pro'), 'teyes-cc4-pro');
});

test('русские слова – по-английски, остальное – транслитом', () => {
  assert.equal(productSlug('Штатная магнитола Teyes CC4 12.3" Audi A6 C7 (2011-2014) Правый руль'), 'teyes-cc4-12-3-audi-a6-c7-2011-2014-rhd');
  assert.equal(productSlug('Цифровая камера 360° (Левая/Правая) для Teyes CC4 PRO (1 шт)'), 'digital-camera-360-left-right-for-teyes-cc4-pro-1-pcs');
  assert.equal(productSlug('Штатная магнитола Teyes CC4 Toyota Fortuner (с конд., без кнопок на руле)'), 'teyes-cc4-toyota-fortuner-with-ac-no-steering-buttons');
  assert.equal(productSlug('Рамка Ёжик'), 'ramka-ezhik');
  assert.equal(productSlug('Teyes CC3 2К 13"'), 'teyes-cc3-2k-13');
  assert.equal(productSlug('Штатная магнитола Teyes CC3L Toyota ВB 2 QNC20'), 'teyes-cc3l-toyota-bb-2-qnc20');
});

test('длина ограничена по границе слова, пустое – item', () => {
  const s = productSlug('Teyes ' + 'word '.repeat(40));
  assert.ok(s.length <= SLUG_MAX && !s.endsWith('-'));
  assert.equal(productSlug('!!!'), 'item');
});

test('раздел и занятый адрес', () => {
  assert.equal(sectionPrefix('toyota'), '/store/catalog/toyota');
  assert.equal(sectionPrefix('teyes'), '/store/catalog_teyes');
  assert.equal(sectionPrefix('accessories'), '/store/accessories');
  assert.equal(sectionPrefix('signaling'), '/store/signaling');
  const taken = new Set(['/store/catalog/kia/teyes-cc3l-kia-rio']);
  assert.equal(productPath('/store/catalog/kia', 'Штатная магнитола Teyes CC3L Kia Rio', taken), '/store/catalog/kia/teyes-cc3l-kia-rio-2');
});

test('длинное слово без дефиса режется до лимита', () => {
  assert.equal(productSlug('a'.repeat(300)).length, 120);
});
