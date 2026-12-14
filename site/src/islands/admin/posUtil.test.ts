// node --experimental-strip-types --test src/islands/admin/posUtil.test.ts
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { cmp, hit, nextDir, sortBy } from './posUtil.ts';

test('числа по величине в обе стороны, пустое – всегда в конце', () => {
  const rows = [5, null, 12, 1, undefined];
  assert.deepEqual(sortBy(rows, (x) => x, 'desc'), [12, 5, 1, null, undefined]);
  assert.deepEqual(sortBy(rows, (x) => x, 'asc'), [1, 5, 12, null, undefined]);
});

test('текст по алфавиту, порядок равных сохраняется', () => {
  const rows = [{ q: 'ялта', i: 1 }, { q: 'автозвук', i: 2 }, { q: 'автозвук', i: 3 }];
  assert.deepEqual(sortBy(rows, (r) => r.q, 'asc').map((r) => r.i), [2, 3, 1]);
  assert.equal(cmp('б', 'а', 'desc') < 0, true);
});

test('первый клик – направление столбца, второй – обратно, третий – снять', () => {
  assert.equal(nextDir(null, 'shows', 'desc'), 'desc');
  assert.equal(nextDir({ key: 'shows', dir: 'desc' }, 'shows', 'desc'), 'asc');
  assert.equal(nextDir({ key: 'shows', dir: 'asc' }, 'shows', 'desc'), null);
  assert.equal(nextDir({ key: 'shows', dir: 'asc' }, 'pos', 'asc'), 'asc');
  assert.equal(nextDir({ key: 'pos', dir: 'desc' }, 'pos', 'asc'), null);
});

test('поиск без регистра и ё', () => {
  assert.equal(hit('Магнитола Тойота Ёлка', 'елка'), true);
  assert.equal(hit('teyes cc3', '  '), true);
  assert.equal(hit('teyes cc3', 'андроид'), false);
});
