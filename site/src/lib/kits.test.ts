import { test } from 'node:test';
import assert from 'node:assert/strict';
import { lineKey, toLines, variantLabel, variantOf } from './kits.ts';

const kit = (title: string, model: string, price = 1) => ({ id: title, title, model, price });

test('рамка, руль и память из названия', () => {
  assert.deepEqual(variantOf('Штатная магнитола Teyes CC4 Toyota RAV4 4 XA40 5 XA50 2012-2018 - 8+128Gb правый руль'), { frame: '', wheel: 'правый руль', memory: '8/128 ГБ' });
  assert.equal(variantOf('Штатная магнитола Teyes CC4 Kia Forte Cerato 3 F1 F3 2013-2017 - 8+128Gb F3').frame, 'F3');
  assert.equal(variantOf('Штатная магнитола Teyes CC4L Toyota Land Cruiser Prado 150 2009-2013 - 4+64Gb тип AB').frame, 'тип AB');
  assert.equal(variantOf('Штатная магнитола Teyes CC3L B Honda City 2014-2017').frame, 'вариант B');
  assert.equal(variantOf('Штатная магнитола Teyes CC4 Pro Mazda Demio DE (2007-2014) (11")').frame, '11"');
  assert.deepEqual(variantOf('Штатная магнитола Teyes CC4 Pro 12.3" Nissan Tiida C13 (2015–2018)'), { frame: '', wheel: '', memory: '' });
});

test('широкий экран – отдельная линейка, у Lux One – нет', () => {
  assert.equal(lineKey(kit('Teyes CC4 12.3" Toyota', 'CC4')), 'CC4 12.3');
  assert.equal(lineKey(kit('Teyes CC4 Toyota', 'CC4')), 'CC4');
  assert.equal(lineKey(kit('LUX ONE 12.3" Toyota', 'LUX ONE')), 'Lux One');
});

test('линейки – от доступной к старшей, цена «от» – самая низкая', () => {
  const lines = toLines([kit('Teyes CC4 Pro X', 'CC4 Pro', 60000), kit('Teyes CC4L X - 6+64Gb', 'CC4L', 31000), kit('Teyes CC4L X - 4+64Gb', 'CC4L', 27000), kit('Teyes CC9 X', 'CC9', 5)]);
  assert.deepEqual(lines.map((l) => [l.key, l.from]), [['CC4L', 27000], ['CC4 Pro', 60000], ['CC9', 5]]);
  assert.deepEqual(lines[0].kits.map((k) => variantLabel(k, lines[0].kits)), ['4/64 ГБ', '6/64 ГБ']);
  assert.equal(variantLabel(lines[1].kits[0], lines[1].kits, '2018–2020'), '2018–2020');
});
