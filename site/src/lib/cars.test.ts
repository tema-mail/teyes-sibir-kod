import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { carName, fitsOf, kitsFor, modelByBody, names, parseQuery, type CarBrand, type Kit } from './cars.ts';

const read = (f: string) => JSON.parse(readFileSync(new URL(`../data/${f}`, import.meta.url), 'utf8'));
const B: CarBrand[] = read('cars.json');
const KITS: Kit[] = read('products.json').filter((p: any) => !['accessories', 'teyes', 'camera'].includes(p.section))
  .map((p: any) => ({ title: p.title, section: p.section, model: p.model, fits: fitsOf(p.title, B, p.section) }));
const D = names(B);
const ask = (s: string) => modelByBody(KITS, parseQuery(s, B, D), B);
const car = (s: string) => { const q = ask(s); return carName(B, q.brand, q.model); };
const fits = (title: string, section: string) => fitsOf(title, B, section).map(([b, m, f, t]) => `${carName(B, b, m)} ${f}-${t}`);

test('машина из названия комплекта', () => {
  assert.deepEqual(fits('Штатная магнитола Teyes CC4 Renault Duster HM 2 II 2020-2023 Arkana 1 I 2019-2023 - 6+64Gb F1', 'renault'), ['Renault Duster 2020-2023', 'Renault Arkana 2019-2023']);
  assert.deepEqual(fits('Штатная магнитола Teyes CC4 Pro 12.3" Toyota Land Cruiser Prado 150 (2009-2013)', 'toyota'), ['Toyota Land Cruiser Prado 2009-2013']);
  assert.deepEqual(fits('Штатная магнитола Teyes CC4L Peugeot 2008 2013-2019 - 4+64Gb', 'peugeot'), ['Peugeot 2008 2013-2019']);
  assert.deepEqual(fits('Штатная магнитола BMW 3 Series E46 1998 - 2006 Teyes Lux One', 'bmw'), ['BMW 3 Series 1998-2006']);
  assert.ok(fits('Штатная магнитола Teyes CC3L Chrysler 300C 1 2004 - 2011', 'chevrolet').includes('Chrysler 300C 2004-2011'));
  assert.deepEqual(fits('Штатная магнитола Teyes CC4 Lexus RX300 RX350 2 XU30 2003-2009', 'lexus'), ['Lexus RX 2003-2009']);
});

test('распознаётся не меньше 99 % комплектов каталога', () => {
  const lost = KITS.filter((k) => !k.fits.length).map((k) => k.title);
  assert.ok(lost.length <= KITS.length * 0.01, `${lost.length} из ${KITS.length}\n${lost.join('\n')}`);
});

const CASES: Record<string, string> = {
  'камри 70': 'Toyota Camry', 'toyota camry 2019': 'Toyota Camry', 'магнитола на тойоту камри 2012 года': 'Toyota Camry', 'крузак 200': 'Toyota Land Cruiser', 'прадо 150': 'Toyota Land Cruiser Prado',
  'ленд крузер прадо 120': 'Toyota Land Cruiser Prado', 'рав4 2015': 'Toyota RAV4', 'RAV 4': 'Toyota RAV4', 'королла филдер': 'Toyota Corolla Fielder', 'королла 2010': 'Toyota Corolla', 'срв 3': 'Honda CR-V', 'хонда срв 2014': 'Honda CR-V',
  'вензель': 'Honda Vezel', 'икстрейл т31': 'Nissan X-Trail', 'х-трейл 32': 'Nissan X-Trail', 'кашкай j10': 'Nissan Qashqai', 'мазда 3 бк': 'Mazda 3 / Axela', 'мазда 6 2010': 'Mazda 6 / Atenza', 'сх5 2018': 'Mazda CX-5', 'mazda cx-5': 'Mazda CX-5',
  'аутлендер 3': 'Mitsubishi Outlander', 'паджеро спорт': 'Mitsubishi Pajero Sport', 'паджеро 4': 'Mitsubishi Pajero', 'форик 2016': 'Subaru Forester', 'гранд витара': 'Suzuki Grand Vitara', 'рх350': 'Lexus RX', 'лексус рх 2008': 'Lexus RX', 'lexus gx460': 'Lexus GX',
  'киа рио 4': 'Kia Rio', 'спортейдж 2017': 'Kia Sportage', 'соренто прайм': 'Kia Sorento', 'сид 2 jd': 'Kia Ceed', 'церато 3': 'Kia Cerato', 'хендай солярис 2018': 'Hyundai Solaris', 'крета 2021': 'Hyundai Creta', 'санта фе 2': 'Hyundai Santa Fe', 'туксон': 'Hyundai Tucson',
  'поло седан': 'Volkswagen Polo', 'тигуан 2': 'Volkswagen Tiguan', 'т5': 'Volkswagen Transporter', 'октавия а7': 'Skoda Octavia', 'веста': 'Lada Vesta', 'лада гранта': 'Lada Granta', 'нива шевроле': 'Chevrolet Niva', 'шнива': 'Chevrolet Niva', 'нива': 'Lada Niva',
  'фокус 3': 'Ford Focus', 'дастер 2015': 'Renault Duster', 'рено логан 2': 'Renault Logan', 'бмв х5 е70': 'BMW X5', 'бмв 3 е90': 'BMW 3 Series', 'bmw 520d': 'BMW 5 Series', 'e46': 'BMW 3 Series', 'w204': 'Mercedes-Benz C-Class', 'ауди а4 б8': 'Audi A4', 'круз 2012': 'Chevrolet Cruze',
  'астра j': 'Opel Astra', 'пежо 308': 'Peugeot 308', 'peugeot 2008 2015': 'Peugeot 2008', 'уаз патриот': 'UAZ Patriot', 'газель некст': 'GAZ Gazelle Next', 'тигго 4': 'Chery Tiggo 4', 'хавал ф7': 'Haval F7 / F7x', 'джолион': 'Haval Jolion', 'кулрей': 'Geely Coolray', 'ховер н5': 'Great Wall Hover H3 / H5',
  // опечатки и чужая раскладка звуков
  'тайота карола': 'Toyota Corolla', 'митсубиси лансер': 'Mitsubishi Lancer', 'спортэйч': 'Kia Sportage', 'camri': 'Toyota Camry', 'hyundai tuscon': 'Hyundai Tucson', 'ниссан мурано 2010': 'Nissan Murano', 'шкода актавиа': 'Skoda Octavia', 'xv70': 'Toyota Camry',
};
test('живая речь → марка и модель', () => {
  const bad = Object.entries(CASES).filter(([q, want]) => car(q) !== want).map(([q, want]) => `${q}: ждали ${want}, вышло ${car(q) || '–'}`);
  assert.deepEqual(bad, []);
});

test('год, руль, серия, память и экран вынимаются из запроса', () => {
  const q = ask('поставить сс4 про на прадо 150 2012 года правый руль 8/128');
  assert.deepEqual([q.year, q.rhd, q.series, q.memory, q.body], [2012, true, 'CC4 Pro', '8+128', ['150']]);
  assert.equal(ask('камри 15 года').year, 2015);
  assert.equal(ask('рав4 98г').year, 1998);
  assert.equal(ask('cc4 12.3 камри').wide, true);
});

test('комплекты подходят под год и кузов', () => {
  const year = kitsFor(KITS, ask('камри 2019'), B).kits;
  assert.ok(year.length > 0 && year.every((k) => k.fits.some((f) => f[2] <= 2019 && f[3] >= 2019)));
  const body = kitsFor(KITS, ask('камри 70'), B);
  assert.ok(body.bodyUsed && body.kits.length > 0);
  assert.ok(body.kits.every((k) => k.fits.some((f) => f[3] >= 2018)), body.kits.map((k) => k.title).join('\n'));
  const prado = kitsFor(KITS, ask('прадо 120'), B).kits;
  assert.ok(prado.length > 0 && prado.every((k) => !/prado\s*150/i.test(k.title) || /120/.test(k.title)), prado.map((k) => k.title).join('\n'));
});

test('не машина – машину не выдумываем', () => {
  for (const s of ['парктроники', 'камера заднего вида', 'микрофон', '', '   ', 'доставка в москву', 'датчики давления'])
    assert.equal(car(s), '', s);
});
