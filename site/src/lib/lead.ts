// Окно записи под карточку товара (Артём 15.12.2026: «уникализировать под каждую страницу… не запрашивай, а подтягивай»):
// машина – из названия товара, заголовок окна – модель и машина. Машину нашли – в окне её не спрашиваем.

import { GOODS } from './sections.ts';

/** Разделы без машины в названии: магнитолы Teyes, комплекты, аксессуары, камеры – там машину спросим. */
const UNIVERSAL = ['teyes', 'catalog', ...GOODS];
/** Годы выпуска в названии: «2010 - 2017», «(1996-2001)», «2023». Модель Peugeot 2008/3008 годом не считается: год – 19xx/20xx
 * с диапазоном или последний в названии. */
const YEARS = /\s+\(?(?:19|20)\d{2}\s*-|\s+\(?(?:19|20)\d{2}\)?(?!.*\b(?:19|20)\d{2}\b)/;

/** Машина товара: от марки раздела до конца названия, без хвоста «Teyes CC3L» («BMW 3 Series E46 1998 - 2006 Teyes CC3L»). */
export function carFromTitle(title: string, brand: string, section: string): string {
  const word = (brand || '').split(' ')[0];
  if (UNIVERSAL.includes(section) || !word) return '';
  const at = title.toLowerCase().indexOf(word.toLowerCase());
  return at < 0 ? '' : title.slice(at).replace(/\s+teyes\b.*$/i, '').trim();
}

/** Короткое имя машины для заголовка: до годов, не больше трёх слов, без хвостовой цифры поколения («Audi A3 2» → «Audi A3»). */
export function carShort(car: string): string {
  const words = car.split(YEARS)[0].trim().split(/\s+/).slice(0, 3);
  while (words.length > 2 && /^(?:\d|I{1,3}|IV|V)$/.test(words[words.length - 1])) words.pop();
  return words.join(' ');
}

/** Заголовок окна записи на карточке. */
export function leadTitle(title: string, model: string, car: string): string {
  const m = model.replace(/К/g, 'K').trim();
  if (car) return `Установка ${m ? `Teyes ${m}` : 'магнитолы'} на ${carShort(car)}`;
  return /^(teyes|starline)/i.test(title) ? `Установка ${title}` : `Установка: ${title.charAt(0).toLowerCase()}${title.slice(1)}`;
}
