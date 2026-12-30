// Сравнение товаров: до четырёх колонок. У магнитол строки – таблица серий Teyes (data/card-details.ts), у аксессуаров – их
// характеристики. «Только отличия» прячет одинаковые строки. Список хранится в браузере и открывается ссылкой ?ids=…
import { useEffect, useState } from 'preact/hooks';
import { carName } from '../lib/cars';
import { isWide, variantOf } from '../lib/kits';
import { isGoods } from '../lib/sections';
import { href, loadIndex, type Index, type Item } from '../lib/index-file';
import { COMPARE_MAX, clearCompare, compared, showToast, toggleCompare } from '../lib/store';

const rub = (n: number) => new Intl.NumberFormat('ru-RU').format(Math.round(n)) + ' ₽';
export type Series = { models: string[]; groups: { title: string; rows: string[][] }[] };
type Row = { name: string; cells: string[] };

/** Группы строк для выбранных товаров; нет данных – «–», пустых строк не показываем. */
export function rowsFor(items: Item[], data: Pick<Index, 'brands' | 'specs'>, series: Series): { title: string; rows: Row[] }[] {
  const col = (i: Item) => (isGoods(i.section) ? -1 : series.models.findIndex((m) => m.toLowerCase() === i.model.toLowerCase()));
  const kit = (i: Item) => i.fits.length > 0;
  const main: Row[] = [
    { name: 'Серия', cells: items.map((i) => (col(i) >= 0 ? `Teyes ${i.model}` : i.model)) },
    { name: 'Подходит на', cells: items.map((i) => i.fits.map(([b, m, from, to]) => `${carName(data.brands, b, m)}${from ? ` ${from}–${to === 9999 ? 'н. в.' : to}` : ''}`).join(', ')) },
    { name: 'Память', cells: items.map((i) => variantOf(i.title).memory) },
    { name: 'Рамка', cells: items.map((i) => (kit(i) ? [variantOf(i.title).frame, variantOf(i.title).wheel].filter(Boolean).join(', ') : '')) },
    { name: 'Широкий экран 12,3"', cells: items.map((i) => (col(i) < 0 ? '' : isWide(i.title) || /lux/i.test(i.model) ? 'да' : 'нет')) },
  ];
  const groups = [{ title: 'Главное', rows: main }];
  if (items.some((i) => col(i) >= 0)) series.groups.forEach((g) => groups.push({ title: g.title, rows: g.rows.map(([name, ...v]) => ({ name, cells: items.map((i) => v[col(i)] || '') })) }));
  const own = [...new Set(items.flatMap((i) => (data.specs[i.id] || []).map(([t]) => t)))];
  if (own.length) groups.push({ title: 'Характеристики', rows: own.map((name) => ({ name, cells: items.map((i) => data.specs[i.id]?.find(([t]) => t === name)?.[1] || '') })) });
  return groups.map((g) => ({ ...g, rows: g.rows.filter((r) => r.cells.some(Boolean)).map((r) => ({ ...r, cells: r.cells.map((c) => c || '–') })) })).filter((g) => g.rows.length);
}

export default function Compare({ series, storeHref }: { series: Series; storeHref: string }) {
  const [data, setData] = useState<Index | null>(null);
  const [failed, setFailed] = useState(false);
  const [diff, setDiff] = useState(false);
  const [shared, setShared] = useState<string[] | null>(null); // чужая ссылка не затирает своё сравнение
  useEffect(() => {
    const ids = (new URLSearchParams(location.search).get('ids') || '').split(',').filter((x) => /^\d+$/.test(x)).slice(0, COMPARE_MAX);
    if (ids.length) setShared(ids);
    loadIndex().then(setData, () => setFailed(true));
  }, []);
  if (failed) return <p class="cmp__msg">Каталог не загрузился. Обновите страницу.</p>;
  if (!data) return <p class="cmp__msg">Загружаем сравнение…</p>;
  const ids = shared || compared.value;
  const items = ids.map((id) => data.items.find((i) => i.id === id)).filter(Boolean) as Item[];
  if (!items.length) return (
    <div class="cmp__empty"><p>Здесь будут товары, которые вы отметите кнопкой «Сравнить» – до {COMPARE_MAX} сразу.</p><a class="btn btn--accent" href={storeHref}>Перейти в магазин</a></div>
  );
  const groups = rowsFor(items, data, series).map((g) => ({ ...g, rows: diff ? g.rows.filter((r) => new Set(r.cells).size > 1) : g.rows })).filter((g) => g.rows.length);
  const remove = (id: string) => (shared ? setShared(shared.filter((x) => x !== id)) : toggleCompare(id));
  const share = async () => {
    const url = `${location.origin}${location.pathname}?ids=${items.map((i) => i.id).join(',')}`;
    try { if (navigator.share) await navigator.share({ title: 'Сравнение магнитол Teyes', url }); else { await navigator.clipboard.writeText(url); showToast('Ссылка скопирована'); } } catch { /* окно закрыли */ }
  };
  return (
    <div class="cmp">
      <div class="cmp__bar">
        {items.length > 1 && <label class="cmp__diff"><input type="checkbox" checked={diff} onChange={(e) => setDiff((e.target as HTMLInputElement).checked)} /> Только отличия</label>}
        <button type="button" class="chip" onClick={share}>Поделиться</button>
        <button type="button" class="chip" onClick={() => { if (shared) setShared(null); else clearCompare(); }}>{shared ? 'Моё сравнение' : 'Очистить'}</button>
      </div>
      <div class="cmp__scroll" tabIndex={0} role="region" aria-label="Таблица сравнения">
        <table style={{ '--cols': items.length }}>
          <thead><tr>
            <th scope="col"><span class="visually-hidden">Характеристика</span></th>
            {items.map((i) => (
              <th scope="col">
                <button type="button" class="cmp__del" aria-label={`Убрать ${i.title}`} onClick={() => remove(i.id)}>×</button>
                <a href={href(i)}>{i.image && <img src={i.image} alt="" width="160" height="160" loading="lazy" />}<span>{i.title}</span></a>
                <b>{i.from ? 'от ' : ''}{rub(i.price)}</b>
              </th>
            ))}
          </tr></thead>
          {groups.map((g) => (
            <tbody>
              <tr class="cmp__group"><th scope="colgroup" colSpan={items.length + 1}><span>{g.title}</span></th></tr>
              {g.rows.map((r) => <tr class={new Set(r.cells).size > 1 ? 'is-diff' : ''}><th scope="row">{r.name}</th>{r.cells.map((c) => <td>{c}</td>)}</tr>)}
            </tbody>
          ))}
        </table>
      </div>
      {diff && !groups.length && <p class="cmp__msg">Отличий нет – характеристики одинаковые.</p>}
      {items.length < COMPARE_MAX && <p class="cmp__msg">Можно добавить ещё {COMPARE_MAX - items.length}. <a href={storeHref}>Вернуться в магазин</a></p>}
    </div>
  );
}
