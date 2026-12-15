import { test } from 'node:test';
import assert from 'node:assert/strict';
import { phoneDigits, phoneView, phoneFull } from './phone.ts';

test('больше 10 цифр не войдёт', () => {
  assert.equal(phoneDigits('953777777777777'), '9537777777');
});

test('8, +7 и 7 в начале – код страны', () => {
  assert.equal(phoneDigits('89531234567'), '9531234567');
  assert.equal(phoneDigits('+7 (953) 123-45-67'), '9531234567');
  assert.equal(phoneDigits('79531234567'), '9531234567');
  assert.equal(phoneDigits('8'), '');
});

test('вид по мере ввода, без разделителя на хвосте', () => {
  assert.equal(phoneView(''), '');
  assert.equal(phoneView('95'), '(95');
  assert.equal(phoneView('953'), '(953');
  assert.equal(phoneView('9531'), '(953) 1');
  assert.equal(phoneView('9531234'), '(953) 123-4');
  assert.equal(phoneView('9531234567'), '(953) 123-45-67');
});

test('Backspace по виду стирает цифру', () => {
  assert.equal(phoneView(phoneDigits('(953) ')), '(953');
});

test('в заявку – только полный номер', () => {
  assert.equal(phoneFull('9531234567'), '+7 (953) 123-45-67');
  assert.equal(phoneFull('953123'), '');
});
