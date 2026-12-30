// Товары и категории магазина для страниц на коде. Данные – site/src/data/*.json (готовит scripts/products.py
// из снимка магазина Tilda): все товары (PER_SECTION = None), total – сколько их в категории магазина;
// parts – служебные страницы разделов Tilda /store/catalog/<uid>-<имя>, товар туда попадает по своим parts.
import products from '../data/products.json';
import catalog from '../data/catalog.json';
import { u } from './site';

// price – цена при оплате наличными (основная); priceCard – цена без скидки: карта, QR, кредит, счёт. Нет priceCard – одна цена.
export type Edition = { id: string; options: Record<string, string>; price: number; priceOld: number; stock: string; priceCard?: number };
export type Addon = { label: string; price: number };
export type Product = {
  id: string; path: string; section: string; brand: string; title: string; descr: string; text: string;
  price: number; priceOld: number; priceCard?: number; mark: string; model: string; sort: number;
  options: { title: string; values: string[] }[]; editions: Edition[]; addons: Addon[];
  characteristics: { title: string; value: string }[]; images: string[]; parts: string[];
  hidden?: boolean; // скрыт в админке – нет на сайте (ни страницы, ни в каталогах)
  videos?: (string | Video)[]; // видео из админки: site/public/video/p/<file>, в галерее сразу после обложки
};
export type Part = { uid: string; path: string; title: string; count: number };
/** Видео товара: файл, обложка-превью (site/public/img/p; если не загрузили – первый кадр) и звук.
 *  На сайте видео всегда запускается само и без звука (иначе браузер не даст автозапуск); sound – показать кнопку звука. */
export type Video = { file: string; poster: string; sound: boolean };
export const videoList = (p: { videos?: (string | Video)[] }): Video[] =>
  (p.videos || []).map((v) => (typeof v === 'string' ? { file: v, poster: '', sound: false } : v));
export type Section = { slug: string; name: string; country: string; count: number; total: number };
/** То, что нужно сетке каталога и корзине, без описаний. */
export type Card = { id: string; path: string; title: string; price: number; priceOld: number; priceCard: number; from: boolean; mark: string; model: string; image: string; brand: string };

/** Цена, за которую товар реально можно купить: у товаров с вариантами – самый дешёвый вариант.
 *  В магазине Tilda базовая цена у 295 товаров ниже любого варианта (29 500 в каталоге, 50 400 при покупке). */
export const minPrice = (p: Product) => (p.editions.length ? Math.min(...p.editions.map((e) => e.price || p.price)) : p.price);

/** Цена без скидки у того же варианта, что и minPrice. */
export const minPriceCard = (p: Product) => {
  const low = minPrice(p);
  return p.editions.find((e) => (e.price || p.price) === low)?.priceCard || p.priceCard || 0;
};

export const ALL_PRODUCTS = products as Product[]; // со скрытыми – для админки
export const PRODUCTS = ALL_PRODUCTS.filter((p) => !p.hidden);
export const SECTIONS = (catalog as { sections: Section[] }).sections;
export const PARTS = (catalog as { parts: Part[] }).parts;

/** Фото товара: site/public/img/p/<имя>.webp. */
export const img = (name?: string) => (name ? u(`/img/p/${name}`) : '');

/** Адрес категории в копии: Магнитолы Teyes, Комплекты Teyes (корень), марка в комплектах. */
export const sectionHref = (slug: string) =>
  slug === 'teyes' ? '/store/catalog_teyes/' : slug === 'catalog' ? '/store/catalog/' : slug === 'camera' ? '/store/camera/'
    : slug === 'accessories' ? '/store/accessories/' : slug === 'signaling' ? '/store/signaling/' : `/store/catalog/${slug}/`;

export const sectionName = (slug: string) =>
  slug === 'teyes' ? 'Магнитолы Teyes' : slug === 'catalog' ? 'Комплекты Teyes' : slug === 'camera' ? 'Камеры' : slug === 'accessories' ? 'Аксессуары Teyes' : slug === 'signaling' ? 'Автосигнализации' : SECTIONS.find((s) => s.slug === slug)?.name || slug;

/** Скидка есть, если старая цена выше текущей у товара или у любого варианта – тогда бейдж «Скидка» сам. */
export const onSale = (p: Product) => p.priceOld > p.price || p.editions.some((e) => e.priceOld > (e.price || p.price));
const markOf = (p: Product) => (onSale(p) ? 'SALE' : p.mark);

export const toCard = (p: Product): Card => ({
  id: p.id, path: p.path, title: p.title, price: minPrice(p), priceOld: p.editions.length ? 0 : p.priceOld, priceCard: minPriceCard(p),
  from: new Set(p.editions.map((e) => e.price)).size > 1, mark: markOf(p), model: p.model,
  image: img(p.images[0]), brand: p.brand,
});

export const bySection = (slug: string) => PRODUCTS.filter((p) => p.section === slug);
export const byPart = (uid: string) => PRODUCTS.filter((p) => p.parts.includes(uid));

/** Похожие: та же модель магнитолы в других марках, затем остальные; без самого товара. */
export function similar(p: Product, n = 8): Card[] {
  const rest = PRODUCTS.filter((x) => x.id !== p.id);
  if (p.section === 'signaling') return rest.filter((x) => x.section === p.section).slice(0, n).map(toCard); // рядом с сигнализацией – остальные комплекты, а не магнитолы
  const same = rest.filter((x) => x.model === p.model);
  return [...same, ...rest.filter((x) => x.model !== p.model)].slice(0, n).map(toCard);
}

/** Модели магнитол в наборе товаров – для фильтра каталога, по частоте; ordered – в порядке товаров
 *  (раздел аксессуаров: порядок типов задаёт импорт, scripts/import_teyes_com_ru.py GROUPS). */
export function models(list: { model: string }[], ordered = false) {
  const count = new Map<string, number>();
  list.forEach((p) => p.model && count.set(p.model, (count.get(p.model) || 0) + 1));
  const out = [...count.entries()];
  return (ordered ? out : out.sort((a, b) => b[1] - a[1])).map(([m]) => m);
}
