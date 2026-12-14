// Общие мелочи раздела «Позиции»: числа, даты, топ-N и цвет места (Positions.tsx и WmMonth.tsx).
import { h, type ComponentChildren } from 'preact';
import { useState } from 'preact/hooks';
export const dm = (iso: string) => `${iso.slice(8, 10)}.${iso.slice(5, 7)}.${iso.slice(2, 4)}`;
export const num = (n: number) => n.toLocaleString('ru-RU');
export const pos = (p: number | null) => (p == null ? '–' : p.toFixed(1).replace('.', ','));
// Топ-N – как в прошлом дашборде и Вебмастере: «позиция 3» = средняя от 3,0 до 3,9, то есть топ-3 – меньше 4
export const inTop = (p: number | null, n: number) => p != null && p < n + 1;
export const cls = (p: number | null) => (p == null ? 'out' : inTop(p, 3) ? 't3' : inTop(p, 10) ? 't10' : inTop(p, 30) ? 't30' : 'out');

// ---------- Сортировка столбцов (Артём 14.12: «фильтры у столбцов, от меньшего к большему и наоборот») ----------

export type Dir = 'asc' | 'desc';
export type Val = number | string | null | undefined;
const empty = (v: Val) => v == null || v === '' || (typeof v === 'number' && Number.isNaN(v));
/** Сравнение ячеек: числа – по величине, текст – по алфавиту; пустое («нет замера», «–») – всегда в конце, это не 0. */
export const cmp = (a: Val, b: Val, dir: Dir) => {
  if (empty(a) || empty(b)) return empty(a) === empty(b) ? 0 : empty(a) ? 1 : -1;
  const r = typeof a === 'number' && typeof b === 'number' ? a - b : String(a).localeCompare(String(b), 'ru');
  return dir === 'asc' ? r : -r;
};
/** Новый массив по столбцу; равные строки сохраняют прежний порядок. */
export const sortBy = <T,>(rows: T[], get: (r: T) => Val, dir: Dir) => [...rows].sort((x, y) => cmp(get(x), get(y), dir));
/** Первый клик – в направлении столбца (числа – от большего, место и текст – от меньшего), второй – обратно,
 *  третий – снять сортировку (null): снова порядок раздела, например «по прибавке людей». */
export const nextDir = (cur: { key: string; dir: Dir } | null, key: string, first: Dir): Dir | null =>
  cur?.key !== key ? first : cur.dir === first ? (first === 'asc' ? 'desc' : 'asc') : null;
/** Поиск по тексту запроса без учёта регистра и «ё». */
export const hit = (text: string, q: string) => {
  const n = (s: string) => s.toLowerCase().replace(/ё/g, 'е').trim();
  return !n(q) || n(text).includes(n(q));
};

export type Cols<T> = Record<string, { get: (r: T) => Val; first?: Dir }>;
/** Сортировка таблицы по клику на заголовок. Пока столбец не выбран – порядок раздела (например, по прибавке людей). */
export function useSort<T>(cols: Cols<T>) {
  const [s, setS] = useState<{ key: string; dir: Dir } | null>(null);
  const apply = (rows: T[]) => (s && cols[s.key] ? sortBy(rows, cols[s.key].get, s.dir) : rows);
  const th = (key: string, label: ComponentChildren, cls = '') => {
    const on = s?.key === key;
    const dir = nextDir(s, key, cols[key]?.first ?? 'desc');
    return h('th', { class: cls, 'aria-sort': on ? (s!.dir === 'asc' ? 'ascending' : 'descending') : 'none' },
      h('button', { type: 'button', class: on ? 'ps-sort on' : 'ps-sort', onClick: () => setS(dir ? { key, dir } : null),
        title: !dir ? 'Снять сортировку' : dir === 'asc' ? 'Сортировать: от меньшего к большему' : 'Сортировать: от большего к меньшему' },
        label, h('span', { class: 'ps-arr', 'aria-hidden': 'true' }, on ? (s!.dir === 'asc' ? '↑' : '↓') : '↕')));
  };
  return { apply, th };
}
