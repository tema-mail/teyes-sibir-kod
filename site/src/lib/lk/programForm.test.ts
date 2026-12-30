// Запуск: node --experimental-strip-types --test src/lib/lk/programForm.test.ts
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { serverSettings } from './program.ts';
import { problems, rulesText, toDraft, toRules, type Rules } from './programForm.ts';

const file = readFileSync(new URL('../../data/loyalty.json', import.meta.url), 'utf8');
const rules = JSON.parse(file) as Rules;

test('открыли и сохранили без правок – файл тот же до знака', () => {
  const same = toRules(toDraft(rules), rules);
  assert.deepEqual(same, rules);
  assert.equal(rulesText(same), file);
  assert.deepEqual(problems(same), []);
});
test('правки формы доходят до настроек движка', () => {
  const d = { ...toDraft(rules), signupBonus: '700', maxRedeemPercent: '25,5', expireAfterDays: '0', friendPercent: '4' };
  const s = serverSettings(toRules(d, rules));
  assert.equal(s.bonus.signupBonus, '700');
  assert.equal(s.bonus.maxRedeemBp, '2550');
  assert.equal(s.bonus.expireAfterDays, null);
  assert.equal(s.referral!.inviter.bp, '400');
});
test('ошибки – словами, пустое поле – не ноль', () => {
  const d = toDraft(rules);
  d.signupBonus = ''; d.paymentDays = '9'; d.friendRub = '0'; d.levels[2]!.fromRub = '40000'; d.levels[1]!.title = ' ';
  const p = problems(toRules(d, rules)).join('|');
  for (const x of ['Баллы за регистрацию', 'Срок оплаты', 'Скидка другу', '«Про»: порог', 'Статус 2: нет названия']) assert.ok(p.includes(x), x);
});
test('пределы движка: то, что он отвергнет, форма не сохраняет', () => {
  const bad = (patch: object) => problems(toRules({ ...toDraft(rules), ...patch }, rules)).length;
  assert.equal(bad({ friendPercent: '0' }), 1);
  assert.equal(bad({ friendPercent: '0,004' }), 1);
  const [a, ...rest] = toDraft(rules).levels;
  assert.equal(bad({ levels: [{ ...a!, title: 'С'.repeat(61) }, ...rest] }), 1);
  assert.equal(bad({ levels: Array.from({ length: 21 }, (_, i) => ({ id: `l${i}`, title: `С${i}`, fromRub: String(i * 1000), percent: '1' })) }), 1);
});
test('«Приведи друга» выключается и включается обратно', () => {
  const off = toRules({ ...toDraft(rules), friendOn: false }, rules);
  assert.equal(serverSettings(off).referral!.enabled, false);
  assert.equal(toDraft(off).friendOn, false);
  assert.equal(rulesText(toRules({ ...toDraft(off), friendOn: true }, off)), file);
});
