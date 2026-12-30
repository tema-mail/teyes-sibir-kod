// Машина из слов: «камри 70», «крузак 200», «сантафе 2014 правый руль» → марка, модель, год, кузов. И обратное – под какие
// машины комплект, из его названия. Подбор по авто (/store/by-car/) и поиск в шапке. Без нейросети: словарь + звучание.
import { BRAND_WORDS, MODEL_WORDS } from './car-names.ts';

export type CarModel = { names: string[]; page?: string; bodies?: [string, number, number][] };
export type CarBrand = { name: string; section: string; page: string; models: CarModel[] };
/** Под что комплект: марка и модель – номера в справочнике, годы включительно (0–9999 – годов в названии нет). */
export type Fit = [brand: number, model: number, from: number, to: number];
export type Query = { brand: number; model: number; year: number; body: string[]; series: string; wide: boolean; rhd: boolean; memory: string; rest: string[]; guess: boolean };
export type Kit = { title: string; section: string; fits: Fit[]; model: string };

export const norm = (s: string) => s.toLowerCase().replace(/ё/g, 'е').replace(/[’'`]/g, '').replace(/[^a-zа-я0-9]+/g, ' ').trim();
const compact = (s: string) => norm(s).replace(/ /g, '');
const esc = (s: string) => s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');

// ——— комплект → машины ———
/** Имя модели в названии: «CR-V» = «CR V» = «CRV»; короткие буквенные (RX, FX, G) – с объёмом: «RX350», «G25». */
function nameRe(name: string): string {
  const parts = name.toLowerCase().match(/[a-zа-я]+|\d+/g) || [];
  const body = parts.map(esc).join('[\\s\\-]*');
  if (/^[A-Z]$/.test(name)) return body + '\\s*\\d{2}[a-z]?';
  return /^[A-Z]{2}$/.test(name) ? body + '(?:\\s*\\d{3}[a-z]{0,2})?' : body;
}
/** Имена из названий магазина, которых нет в справочнике. */
const TITLE_NAMES: Record<string, string[]> = {
  'Kia|Cerato': ['Forte'], 'Kia|Mohave': ['Borrego'], 'GAZ|Gazelle Business': ['Gazelle Busines'], 'Toyota|bB': ['ВB'], 'Lifan|Solano 620': ['620EV'],
  ...Object.fromEntries([1, 2, 3, 4, 5, 6, 7].map((n) => [`BMW|${n} Series`, [`${n} серии`, `BMW ${n}`]])),
};
const cache = new Map<string, { model: number; re: RegExp }[]>();
function patterns(brand: CarBrand) {
  let list = cache.get(brand.name);
  if (!list) {
    list = brand.models.flatMap((m, model) => [...m.names, ...(TITLE_NAMES[`${brand.name}|${m.names.join(' / ')}`] || [])]
      .map((n) => ({ model, len: compact(n).length, re: new RegExp(`(?<![a-zа-я0-9])${nameRe(n)}(?![a-zа-я0-9])`, 'g') })))
      .sort((a, b) => b.len - a.len);
    cache.set(brand.name, list);
  }
  return list;
}
const SERIES = /(?:штатная\s+)?(?:магнитола\s+)?teyes\s+(?:cc\s?\d\s?l?(?:\s?2[kк])?(?:\s+pro)?|lux\s+one|x1|spro|tpro)(?:\s+plus)?/i;
const RANGE = /\(?((?:19|20)\d\d)\s*[-–]\s*((?:19|20)\d\d|н\.?\s?в\.?)?\)?|\(((?:19|20)\d\d)\+?\)|((?:19|20)\d\d)\+?(?=\s*(?:$|[-–]\s*\d\+))/gi;

/** Машины комплекта по названию. В одном названии бывает несколько машин, у каждой свои годы:
 *  «Renault Duster HM 2020-2023 Arkana 1 2019-2023». Марка – раздел магазина и всё, что названо прямо («Chrysler 300C» лежит в Chevrolet). */
export function fitsOf(title: string, brands: CarBrand[], section: string): Fit[] {
  const text = title.replace(SERIES, ' ').toLowerCase().replace(/nissanx/, 'nissan x');
  const named = brands.map((b, i) => ({ b, i })).filter(({ b }) => new RegExp(`(?<![a-z])(?:${b.name.toLowerCase().split(' / ').map((n) => n.split(/[\s-]+/).map(esc).join('[\\s-]*')).join('|')})(?![a-z])`).test(text));
  const own = brands.map((b, i) => ({ b, i })).filter(({ b }) => b.section === section);
  // Марка прямо названа, а раздела – нет («Fiat Doblo» в Citroen): своей марки в названии не ищем
  const look = named.length && !named.some((x) => own.some((o) => o.i === x.i)) ? named : [...own, ...named.filter((x) => !own.some((o) => o.i === x.i))];
  const out: Fit[] = [];
  let at = 0, last: [number, number][] = [];
  const take = (piece: string) => {
    const found: [number, number, number][] = [];
    let left = piece;
    for (const { b, i } of look) for (const { model, re } of patterns(b)) {
      left = left.replace(re, (w, ...a) => { found.push([a[a.length - 2] as number, i, model]); return '#'.repeat(w.length); });
    }
    return found.sort((a, b) => a[0] - b[0]).map(([, i, m]) => [i, m] as [number, number]);
  };
  const add = (list: [number, number][], from: number, to: number) => list.forEach(([b, m]) => {
    if (!out.some((f) => f[0] === b && f[1] === m && f[2] === from && f[3] === to)) out.push([b, m, from, to]);
  });
  for (const r of text.matchAll(RANGE)) {
    const models = take(text.slice(at, r.index));
    at = r.index + r[0].length;
    if (models.length) last = models;
    const from = Number(r[1] || r[3] || r[4]);
    const to = r[1] ? (/^\d/.test(r[2] || '') ? Number(r[2]) : 9999) : /\+/.test(r[0]) ? 9999 : from;
    add(last, Math.min(from, to), Math.max(from, to));
  }
  add(take(text.slice(at)).filter(([b, m]) => !out.some((f) => f[0] === b && f[1] === m)), 0, 9999); // годов нет – уточним по фото панели
  return out;
}

// ——— слова → машина ———
const SOUND: [RegExp, string][] = [
  [/дж/g, 'j'], [/кс/g, 'x'], [/ейдж|эйдж|аж$/g, 'aj'], [/ш|щ/g, 's'], [/ч/g, 'c'], [/ц/g, 's'], [/ж/g, 'j'], [/ю/g, 'u'], [/я/g, 'a'], [/х/g, 'h'], [/ь|ъ/g, ''],
  [/э/g, 'e'], [/ы|й|и/g, 'i'],
];
const RU = 'абвгдезклмнопрстуф', EN = 'abvgdezklmnoprstuf';
/** Грубое звучание: «туксон» и «tucson», «соренто» и «sorento» дают один ключ. */
export function sound(word: string): string {
  let s = word;
  for (const [re, to] of SOUND) s = s.replace(re, to);
  s = [...s].map((c) => (RU.includes(c) ? EN[RU.indexOf(c)] : c)).join('');
  return s.replace(/ph/g, 'f').replace(/ck|c(?![ehiy])|q/g, 'k').replace(/c(?=[eiy])/g, 's').replace(/ch|sh/g, 's').replace(/y/g, 'i').replace(/w/g, 'v')
    .replace(/ou|oo/g, 'u').replace(/ea|ae/g, 'e').replace(/ge$/g, 'j').replace(/x/g, 'ks').replace(/(.)\1+/g, '$1');
}
/** Расстояние с перестановкой соседних букв, с выходом раньше: нужно только «не больше max». */
export function near(a: string, b: string, max: number): boolean {
  if (Math.abs(a.length - b.length) > max) return false;
  let p2: number[] = [], p = Array.from({ length: b.length + 1 }, (_, i) => i);
  for (let i = 1; i <= a.length; i++) {
    const row = [i];
    for (let j = 1; j <= b.length; j++) {
      const same = a[i - 1] === b[j - 1];
      row[j] = Math.min(p[j] + 1, row[j - 1] + 1, p[j - 1] + (same ? 0 : 1));
      if (i > 1 && j > 1 && a[i - 1] === b[j - 2] && a[i - 2] === b[j - 1]) row[j] = Math.min(row[j], p2[j - 2] + 1);
    }
    if (Math.min(...row) > max) return false;
    p2 = p; p = row;
  }
  return p[b.length] <= max;
}

type Word = { key: string; brand: number; model: number };
export type Names = { list: Word[]; exact: Map<string, Word[]>; sounds: { s: string; w: Word }[] };
/** Словарь поиска: имена справочника + русские и сленговые. Собирается один раз в браузере. */
export function names(brands: CarBrand[]): Names {
  const list: Word[] = [];
  const push = (word: string, brand: number, model: number) => { const key = compact(word); if (key) list.push({ key, brand, model }); };
  brands.forEach((b, i) => {
    [...b.name.split(' / '), ...(BRAND_WORDS[b.name] || '').split(',')].forEach((w) => push(w, i, -1));
    b.models.forEach((m, j) => [...m.names, ...(MODEL_WORDS[`${b.name}|${m.names.join(' / ')}`] || '').split(',')].forEach((w) => push(w, i, j)));
  });
  const exact = new Map<string, Word[]>();
  list.forEach((w) => { const have = exact.get(w.key) || []; if (!have.some((x) => x.brand === w.brand && x.model === w.model)) exact.set(w.key, [...have, w]); });
  return { list, exact, sounds: list.filter((w) => w.key.length > 3 && !/\d/.test(w.key)).map((w) => ({ s: sound(w.key), w })) };
}

const STOP = new Set(('магнитола магнитолу магнитолы магнитол автомагнитола штатная штатную на для в во с и под к по мне нужна нужен хочу есть ли сколько стоит цена купить поставить установка установить подобрать подбор ' +
  'teyes тиайс тейс тейес теес тиэс тайес мультимедиа мультимедию андроид android экран год года г гв годов выпуска кузов кузове авто машина машину новосибирск комплект рамка рамку рамкой дюймов дюйма').split(' '));
const LOOK: Record<string, string> = { а: 'a', в: 'b', е: 'e', к: 'k', м: 'm', н: 'h', о: 'o', р: 'p', с: 'c', т: 't', у: 'y', х: 'x', ж: 'j', ф: 'f', д: 'd', л: 'l', г: 'g' };
const latin = (s: string) => [...s].map((c) => LOOK[c] || c).join('');
/** Слова не про машину: по звучанию их не угадываем («вида» – не «Tiida»). */
const THING = /^(камер|парк|микрофон|датчик|регистр|видеорег|давлен|шин|антенн|сканер|кноп|стекл|достав|москв|оплат|гарант|вид|задн|передн|круг|обзор|звук|динамик|сабвуф|усилит|сигнал|пластин|кабел|карт|памят)/;
/** Буквы с цифрами одного слова: «е 90» не склеиваем, «xv70» оставляем. */
const isBody = (t: string) => /\d/.test(t) && t.length <= 5;

export function parseQuery(input: string, brands: CarBrand[], dict: Names): Query {
  const q: Query = { brand: -1, model: -1, year: 0, body: [], series: '', wide: false, rhd: false, memory: '', rest: [], guess: false };
  let s = ' ' + input.toLowerCase().replace(/ё/g, 'е') + ' ';
  const cut = (re: RegExp, f: (m: RegExpMatchArray) => void) => { const m = s.match(re); if (m) { f(m); s = s.replace(re, ' '); } };
  cut(/(\d{1,2})\s*(?:\+|\/)\s*(\d{2,3})(?:\s*(?:gb|гб))?/, (m) => { if (Number(m[2]) >= 32) q.memory = `${m[1]}+${m[2]}`; });
  cut(/12[.,']\s?3"?/, () => { q.wide = true; });
  cut(/(?:[cс][cс]\s?4\s?[lл]|[cс][cс]\s?4\s?(?:pro|про)|[cс][cс]\s?4|[cс][cс]\s?3\s?[lл]|[cс][cс]\s?3(?:\s?2[kк])?|lux\s?one|люкс\s?(?:one|ван|уан))(?![a-zа-я0-9])/, (m) => {
    const k = latin(m[0].replace(/\s/g, '').replace('про', 'pro'));
    q.series = k === 'cc4l' ? 'CC4L' : k === 'cc4pro' ? 'CC4 Pro' : k === 'cc4' ? 'CC4' : k === 'cc3l' ? 'CC3L' : k.startsWith('cc3') ? 'CC3 2К' : 'Lux One';
  });
  cut(/прав[а-я]*\s*рул[а-я]*|праворук[а-я]*|праворул[а-я]*|(?<![a-z])rhd(?![a-z])/, () => { q.rhd = true; });
  cut(/лев[а-я]*\s*рул[а-я]*/, () => {});
  cut(/(?<!\d)(\d\d)\s*(?:г|год|года|г\.в\.?|гв)(?![а-я])/, (m) => { const y = Number(m[1]); q.year = y > 40 ? 1900 + y : 2000 + y; });

  const tokens = norm(s).split(' ').filter((t) => t && !STOP.has(t));
  const used = tokens.map(() => false);
  type Hit = { at: number; n: number; words: Word[] };
  /** Все точные совпадения фраз до четырёх слов, длинные вперёд. */
  const hits = (ok: (w: Word) => boolean): Hit[] => {
    const out: Hit[] = [];
    for (let n = Math.min(4, tokens.length); n > 0; n--) for (let at = 0; at + n <= tokens.length; at++) {
      if (used.slice(at, at + n).some(Boolean)) continue;
      const key = tokens.slice(at, at + n).join('');
      const words = [...(dict.exact.get(key) || []), ...(latin(key) !== key ? dict.exact.get(latin(key)) || [] : [])].filter(ok);
      if (words.length) out.push({ at, n, words });
    }
    return out.sort((a, b) => tokens.slice(b.at, b.at + b.n).join('').length - tokens.slice(a.at, a.at + a.n).join('').length);
  };
  const mark = (h: { at: number; n: number }) => { for (let i = h.at; i < h.at + h.n; i++) used[i] = true; };
  const isYear = (t: string) => /^(19[89]\d|20[0-3]\d)$/.test(t);

  const brandHit = hits((w) => w.model < 0)[0];
  if (brandHit) q.brand = brandHit.words[0].brand;
  // Модель ищем вместе со словом марки («мазда 3», «нива шевроле»), год моделью не считаем, если есть что-то ещё («пежо 2008 2015» – модель и год)
  const modelHits = hits((w) => w.model >= 0 && (q.brand < 0 || w.brand === q.brand || !brandHit || brandHit.n < 1)).filter((h) => !(h.n === 1 && isYear(tokens[h.at]) && q.brand < 0));
  const wide = hits((w) => w.model >= 0).find((h) => h.n > 1 && brandHit && h.at <= brandHit.at && h.at + h.n >= brandHit.at + brandHit.n);
  const best = wide && (!modelHits[0] || wide.n > modelHits[0].n) ? wide : modelHits[0];
  if (best) {
    const w = best.words.find((x) => brands[x.brand].section) || best.words[0];
    q.brand = w.brand; q.model = w.model; mark(best);
  }
  if (brandHit) mark(brandHit);

  tokens.forEach((t, i) => { if (!used[i] && isYear(t)) { q.year = Number(t); used[i] = true; } });
  // Опечатки и незнакомое написание – по звучанию, сначала марка, потом модель внутри неё
  for (const wantModel of [false, true]) {
    if (wantModel ? q.model >= 0 : q.brand >= 0) continue;
    let found: { w: Word; at: number; d: number } | null = null;
    tokens.forEach((t, at) => {
      if (used[at] || t.length < 4 || /\d/.test(t) || THING.test(t)) return;
      const key = sound(t);
      for (const { s: other, w } of dict.sounds) {
        if ((w.model >= 0) !== wantModel || (wantModel && q.brand >= 0 && w.brand !== q.brand)) continue;
        const max = Math.min(key.length, other.length) >= 7 ? 2 : Math.min(key.length, other.length) >= 5 ? 1 : 0;
        for (let d = 0; d <= max; d++) if ((!found || d < found.d) && near(key, other, d)) { found = { w, at, d }; break; }
      }
    });
    if (found) { const f = found as { w: Word; at: number }; q.brand = f.w.brand; if (wantModel) q.model = f.w.model; used[f.at] = true; q.guess = true; }
  }
  // «бмв 320», «бмв 3» – серия по первой цифре
  if (q.brand >= 0 && q.model < 0 && brands[q.brand].name === 'BMW') {
    const at = tokens.findIndex((t, i) => !used[i] && /^[1-7](\d\d[a-zа-я]{0,2})?$/.test(t));
    const model = at < 0 ? -1 : brands[q.brand].models.findIndex((m) => m.names[0] === `${tokens[at][0]} Series`);
    if (model >= 0) { q.model = model; used[at] = true; }
  }
  tokens.forEach((t, i) => { if (used[i]) return; const l = latin(t); if (isBody(l)) q.body.push(l); else q.rest.push(t); });
  return q;
}

// ——— подходящие комплекты ———
const words = (title: string) => norm(title.replace(SERIES, ' ').replace(RANGE, ' ')).split(' ').map(latin);
/** «70» подходит к «XV70» и «V70», «e90» – только к себе. */
const hasBody = (title: string, body: string) => words(title).some((w) => w === body || (/^\d{2,3}$/.test(body) && new RegExp(`^[a-z]{1,4}${body}$`).test(w)));
export const isRhd = (title: string) => /прав[а-я]*\s*руль|right\s*hand|\brhd\b/i.test(title);

/** Комплекты под машину. bodyUsed – кузов из запроса нашёлся (в названиях или в годах кузова). */
export function kitsFor<T extends Kit>(all: T[], q: Query, brands: CarBrand[]): { kits: T[]; bodyUsed: boolean } {
  const b = brands[q.brand];
  if (!b) return { kits: [], bodyUsed: false };
  const mine = (f: Fit) => f[0] === q.brand && (q.model < 0 || f[1] === q.model);
  let kits = all.filter((k) => k.fits.some(mine) || (q.model < 0 && !!b.section && k.section === b.section));
  let bodyUsed = false;
  for (const body of q.body) {
    const byTitle = kits.filter((k) => hasBody(k.title, body));
    const years = (q.model >= 0 ? b.models[q.model].bodies || [] : []).filter(([name]) => name.toLowerCase().split(' ').some((w) => w === body || w.replace(/^[a-z]+/, '') === body));
    const byYears = years.length ? kits.filter((k) => k.fits.some((f) => mine(f) && years.some(([, from, to]) => overlap(f, from, to || 9999) >= 2))) : [];
    const next = [...new Set([...byTitle, ...byYears])];
    if (next.length) { kits = next; bodyUsed = true; }
  }
  if (q.year) kits = kits.filter((k) => k.fits.some((f) => mine(f) && f[2] <= q.year && q.year <= f[3]));
  if (q.rhd && kits.some((k) => isRhd(k.title))) kits = kits.filter((k) => isRhd(k.title));
  return { kits: kits.slice(), bodyUsed };
}
/** Сколько лет общих у комплекта и кузова: один год на стыке поколений – ещё не совпадение. */
const overlap = (f: Fit, from: number, to: number) => Math.min(f[3], to) - Math.max(f[2], from) + 1;

/** Кузов без модели («xv70», «e90», «w204») – модель, у которой он чаще всего в названиях. */
export function modelByBody(all: Kit[], q: Query, brands: CarBrand[]): Query {
  if (q.model >= 0 || !q.body.length) return q;
  const count = new Map<string, number>();
  all.forEach((k) => {
    const f = k.fits.find((x) => q.brand < 0 || x[0] === q.brand);
    if (f && q.body.every((x) => x.length > 2 && words(k.title).includes(x))) count.set(`${f[0]}|${f[1]}`, (count.get(`${f[0]}|${f[1]}`) || 0) + 1);
  });
  const top = [...count.entries()].sort((a, b) => b[1] - a[1])[0];
  if (!top) return q;
  const [brand, model] = top[0].split('|').map(Number);
  return { ...q, brand, model, guess: true };
}
/** Имя для людей: «Toyota Camry», «Mazda 3 / Axela». */
export const carName = (brands: CarBrand[], brand: number, model = -1) => {
  const b = brands[brand]; if (!b) return '';
  const m = model >= 0 ? b.models[model].names.join(' / ') : '';
  return !m ? b.name : m.startsWith(b.name + ' ') ? m : `${b.name} ${m}`;
};
