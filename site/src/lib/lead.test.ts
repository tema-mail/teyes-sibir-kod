import { test } from 'node:test';
import assert from 'node:assert/strict';
import { carFromTitle, carShort, leadTitle } from './lead.ts';

test('машина из названия – с марки раздела', () => {
  assert.equal(carFromTitle('Штатная магнитола Teyes CC3L Dacia Duster 2010 - 2017', 'Dacia', 'dacia'), 'Dacia Duster 2010 - 2017');
  assert.equal(carFromTitle('Штатная магнитола BMW 3 Series E46 1998 - 2006 Teyes CC3L', 'BMW', 'bmw'), 'BMW 3 Series E46 1998 - 2006');
  assert.equal(carFromTitle('Teyes CC4 Pro', '', 'teyes'), '');
  assert.equal(carFromTitle('Штатная магнитола Teyes CC3 2K Vortex Estina 2008 - 2012', 'Chery', 'chery'), '');
});

test('Peugeot 2008 – модель, а не год', () => {
  assert.equal(carShort('Peugeot 2008 2013 - 2019'), 'Peugeot 2008');
  assert.equal(carShort('Peugeot 3008 1 2009-2016'), 'Peugeot 3008');
});

test('короткое имя: до годов, без цифры поколения', () => {
  assert.equal(carShort('Audi A3 2 8P S3 2 RS3 1 2003 - 2013'), 'Audi A3');
  assert.equal(carShort('Toyota Land Cruiser Prado 150 2009 - 2017'), 'Toyota Land Cruiser');
  assert.equal(carShort('Toyota Ipsum 1 (1996-2001) (0din)'), 'Toyota Ipsum');
  assert.equal(carShort('LADA Vesta NG 2023'), 'LADA Vesta NG');
  assert.equal(carShort('Dacia Duster 2010 - 2017'), 'Dacia Duster');
});

test('заголовок окна', () => {
  assert.equal(leadTitle('x', 'CC3 2К', 'Audi A3 2 8P 2003 - 2013'), 'Установка Teyes CC3 2K на Audi A3');
  assert.equal(leadTitle('Teyes CC4 Pro', 'CC4 Pro', ''), 'Установка Teyes CC4 Pro');
  assert.equal(leadTitle('Видеорегистратор Teyes X5', '', ''), 'Установка: видеорегистратор Teyes X5');
});
