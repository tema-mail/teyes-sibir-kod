import { test } from 'node:test';
import assert from 'node:assert/strict';
import { phoneDigits, phoneView, phoneFull, phoneInput, phoneBackspace } from './phone.ts';

test('больше 10 цифр не войдёт', () => {
  assert.equal(phoneDigits('953777777777777'), '9537777777');
});

test('8, +7 и 7 перед номером – код страны', () => {
  assert.equal(phoneDigits('89531234567'), '9531234567');
  assert.equal(phoneDigits('+7 (953) 123-45-67'), '9531234567');
  assert.equal(phoneDigits('79531234567'), '9531234567');
  assert.equal(phoneDigits('8 (812) 123-45-67'), '8121234567');
  assert.equal(phoneDigits('+7 383 123-45-67'), '3831234567');
});

test('городские коды на 8 вводятся как есть', () => {
  let d = '';
  for (const c of '8121234567') d = phoneDigits(phoneView(d) + c);
  assert.equal(d, '8121234567');
  assert.equal(phoneDigits(phoneView(d) + '5'), '8121234567'); // одиннадцатая цифра не входит и не сдвигает номер
});

test('набор с восьмёркой впереди: на 11-й цифре 8 уходит', () => {
  let d = '';
  for (const c of '89531234567') d = phoneDigits(phoneView(d) + c);
  assert.equal(d, '9531234567');
});

test('вид по мере ввода, без разделителя на хвосте', () => {
  assert.equal(phoneView(''), '');
  assert.equal(phoneView('95'), '(95');
  assert.equal(phoneView('9531'), '(953) 1');
  assert.equal(phoneView('9531234'), '(953) 123-4');
  assert.equal(phoneView('9531234567'), '(953) 123-45-67');
});

test('правка в середине: курсор остаётся на месте', () => {
  // «(953) 123-45-67», стёрли «2» (курсор был после неё, позиция 8 → 7)
  const r = phoneInput('(953) 13-45-67', 7);
  assert.equal(r.digits, '953134567');
  assert.equal(phoneView(r.digits).slice(0, r.caret), '(953) 1');
  // вписали «8» туда же
  const v = phoneView(r.digits);
  const r2 = phoneInput(v.slice(0, r.caret) + '8' + v.slice(r.caret), r.caret + 1);
  assert.equal(r2.digits, '9531834567');
  assert.equal(phoneView(r2.digits).slice(0, r2.caret), '(953) 18');
});

test('Backspace за разделителем стирает цифру перед ним', () => {
  const v = '(953) 123-45-67';
  const r = phoneBackspace(v, 6); // курсор после «) »
  assert.deepEqual(r && phoneView(r.digits), '(951) 234-56-7');
  assert.equal(phoneBackspace(v, 4), null); // перед курсором цифра – обычный Backspace
});

test('в заявку – только полный номер', () => {
  assert.equal(phoneFull('9531234567'), '+7 (953) 123-45-67');
  assert.equal(phoneFull('953123'), '');
});
