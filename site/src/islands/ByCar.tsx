// Подбор по авто: одна строка («крузак 200 2018 правый руль») или списки «марка – модель – год». Источник правды – текст:
// списки его дописывают. Итог – не сорок похожих карточек, а линейки Teyes с ценой «от» и выбором рамки, руля и памяти.
import type { ComponentChildren } from 'preact';
import { useEffect, useMemo, useRef, useState } from 'preact/hooks';
import { find, yearsOf } from '../lib/find';
import { carName, type Fit } from '../lib/cars';
import { toLines, variantLabel, type Line } from '../lib/kits';
import { href, loadIndex, type Index, type Item } from '../lib/index-file';
import { u } from '../lib/site';
import { addToCart, compared, isCompared, toggleCompare } from '../lib/store';
import ProductCard from './ProductCard';

const rub = (n: number) => new Intl.NumberFormat('ru-RU').format(Math.round(n)) + ' ₽';
const EXAMPLES = ['Камри 70', 'Прадо 150', 'Солярис 2018', 'Рав 4 2015 правый руль', 'Кашкай j11', 'Веста'];
const span = (f?: Fit) => (!f || f[2] === 0 ? '' : f[3] === 9999 ? `с ${f[2]}` : f[2] === f[3] ? `${f[2]}` : `${f[2]}–${f[3]}`);

/** Карточка серии: все одной высоты и строения – фото, название, чем хороша, комплектация, цена и кнопка внизу. */
function LineCard({ line, car, fitOf, open }: { line: Line<Item>; car: string; fitOf: (i: Item) => Fit | undefined; open: boolean }) {
  const [id, setId] = useState(line.kits[0].id);
  const kit = line.kits.find((k) => k.id === id) || line.kits[0];
  const box = useRef<HTMLElement>(null);
  useEffect(() => { if (open) box.current?.scrollIntoView({ block: 'center' }); }, []);
  compared.value;
  const on = isCompared(kit.id);
  const years = new Set(line.kits.map((k) => span(fitOf(k)))).size > 1;
  const label = (k: Line<Item>['kits'][number]) => {
    const y = span(fitOf(k)), v = variantLabel(k, line.kits);
    return years && y ? (v === 'Один вариант' ? y : `${y} · ${v}`) : v;
  };
  return (
    <article class={`bkit${open ? ' is-open' : ''}`} ref={box}>
      <a class="bkit__img" href={href(kit)} tabIndex={-1} aria-hidden="true">{kit.image && <img src={kit.image} alt="" width="480" height="480" loading="lazy" />}</a>
      <div class="bkit__body">
        <h3><a href={href(kit)}>{line.name}</a></h3>
        {line.note && <p class="bkit__note">{line.note}</p>}
      </div>
      {line.kits.length > 1 ? (
        <label class="bkit__pick"><span>Комплектация</span>
          <select value={kit.id} onChange={(e) => setId((e.target as HTMLSelectElement).value)}>
            {line.kits.map((k) => <option value={k.id}>{label(k)} – {k.from ? 'от ' : ''}{rub(k.price)}</option>)}
          </select>
        </label>
      ) : <p class="bkit__pick"><span>Комплектация</span><b>{label(kit)}</b></p>}
      <div class="bkit__buy">
        <p class="bkit__price"><b>{kit.from ? 'от ' : ''}{rub(kit.price)}</b>{kit.priceCard > 0 && <small>{rub(kit.priceCard)} без скидки</small>}</p>
        {/* у товара с вариантами цену решает выбор на карточке – в корзину отсюда кладём только однозначный */}
        {kit.from ? <a class="btn btn--accent" href={href(kit)}>Выбрать</a>
          : <button type="button" class="btn btn--accent" onClick={() => addToCart({ id: kit.id, title: kit.title, path: kit.path, image: kit.image, variant: '', addons: [], price: kit.price })}>В корзину</button>}
        <button type="button" class="bkit__cmp" aria-pressed={on} onClick={() => toggleCompare(kit.id)}>{on ? 'В сравнении ✓' : 'Сравнить'}</button>
      </div>
      <span class="visually-hidden">{line.name} для {car}</span>
    </article>
  );
}

/** Есть запрос – страница показывает только ответ (bycar.css, :root[data-bq]); метку до загрузки ставит скрипт страницы. */
const mark = (q: string) => document.documentElement.toggleAttribute('data-bq', !!q.trim());

/** children – крошки, H1 и лид первого экрана (из страницы: видны поиску без скрипта). */
export default function ByCar({ children }: { children?: ComponentChildren }) {
  const [text, setText] = useState('');
  const [asked, setAsked] = useState('');
  const [line, setLine] = useState('');
  const [data, setData] = useState<Index | null>(null);
  const [failed, setFailed] = useState(false);
  useEffect(() => {
    const read = () => { const p = new URLSearchParams(location.search); const q = p.get('q') || ''; setText(q); setAsked(q); setLine(p.get('line') || ''); mark(q); };
    read();
    loadIndex().then(setData, () => setFailed(true));
    addEventListener('popstate', read);
    return () => removeEventListener('popstate', read);
  }, []);
  const go = (q: string) => {
    setText(q); setAsked(q); setLine(''); mark(q);
    history.pushState(null, '', q.trim() ? `?q=${encodeURIComponent(q.trim())}` : location.pathname);
  };

  const r = useMemo(() => (data && asked.trim() ? find(data.items, data.brands, asked) : null), [data, asked]);
  const brands = data?.brands || [];
  const car = r?.car || null;
  const name = car ? carName(brands, car.brand, car.model) : '';
  const model = car && car.model >= 0 ? brands[car.brand].models[car.model] : null;
  // Год и кузов – отдельно от списка лет: лет в выборе должно быть столько, сколько есть у модели, а не у выбранного года
  const years = useMemo(() => (data && car && car.model >= 0 ? yearsOf(find(data.items, brands, name).kits, car.brand, car.model, new Date().getFullYear()) : []), [data, name]);
  const fitOf = (i: Item) => i.fits.find((f) => f[0] === car?.brand && f[1] === car?.model && (!car?.year || (f[2] <= car.year && car.year <= f[3])));
  const lines = car && car.model >= 0 && r ? toLines(r.kits) : [];
  const shop = useMemo(() => brands.map((b, i) => ({ b, i })).filter(({ b, i }) => b.section || (data?.items || []).some((x) => x.fits.some((f) => f[0] === i))).sort((a, b) => a.b.name.localeCompare(b.b.name)), [data]);
  const modelsIn = useMemo(() => {
    if (!data || !car) return [];
    const n = new Map<number, number>();
    data.items.forEach((x) => new Set(x.fits.filter((f) => f[0] === car.brand).map((f) => f[1])).forEach((m) => n.set(m, (n.get(m) || 0) + 1)));
    return [...n.entries()].sort((a, b) => b[1] - a[1]).map(([m]) => m);
  }, [data, car?.brand]);
  const withRest = (y: number) => [name, y || '', car?.rhd ? 'правый руль' : ''].filter(Boolean).join(' ');

  return (
    <div class="bycar">
      <section class="bhero"><div class="wrap bhero__in">
      {children}
      <form class="bycar__form" role="search" onSubmit={(e) => { e.preventDefault(); go(text); }}>
        <input type="search" name="q" value={text} onInput={(e) => setText((e.target as HTMLInputElement).value)} autocomplete="off" enterkeyhint="search"
          placeholder="Крузак 200 2018" aria-label="Марка, модель и год" />
        <button class="btn btn--accent" type="submit">Подобрать</button>
      </form>
      <div class="bycar__picks">
        <select aria-label="Марка" value={car ? String(car.brand) : ''} disabled={!data} onChange={(e) => { const v = (e.target as HTMLSelectElement).value; go(v ? brands[+v].name : ''); }}>
          <option value="">Марка</option>
          {shop.map(({ b, i }) => <option value={String(i)}>{b.name}</option>)}
        </select>
        <select aria-label="Модель" value={car && car.model >= 0 ? String(car.model) : ''} disabled={!car || !modelsIn.length} onChange={(e) => { const v = (e.target as HTMLSelectElement).value; go(carName(brands, car!.brand, v ? +v : -1)); }}>
          <option value="">Модель</option>
          {[...modelsIn].sort((a, b) => brands[car!.brand].models[a].names[0].localeCompare(brands[car!.brand].models[b].names[0], 'en', { numeric: true })).map((m) => <option value={String(m)}>{brands[car!.brand].models[m].names.join(' / ')}</option>)}
        </select>
        <select aria-label="Год выпуска" value={car?.year ? String(car.year) : ''} disabled={!years.length} onChange={(e) => go(withRest(+(e.target as HTMLSelectElement).value))}>
          <option value="">Год</option>
          {years.map((y) => <option value={String(y)}>{y}</option>)}
        </select>
      </div>
      {!asked.trim() && <div class="bycar__ex"><span>Попробуйте:</span>{EXAMPLES.map((x) => <button type="button" class="chip" onClick={() => go(x)}>{x}</button>)}</div>}
      </div></section>

      <div class="wrap bycar__out" aria-live="polite">
        {failed && <p class="bycar__msg">Каталог не загрузился. Обновите страницу или позвоните – подберём по телефону.</p>}
        {!data && !failed && asked.trim() && <p class="bycar__msg">Подбираем…</p>}

        {car && (
          <header class="bycar__head">
            <h2>{name}{car.year ? `, ${car.year} год` : ''}{car.rhd ? ', правый руль' : ''}</h2>
            {car.guess && <p>Похоже, вы имели в виду {name}. Если нет – поправьте марку или модель выше.</p>}
            {model?.page && <a href={u(model.page)}>Установка на {name}: работы и порядок →</a>}
          </header>
        )}
        {car && car.model < 0 && modelsIn.length > 0 && (
          <div class="bycar__models">{modelsIn.map((m) => <button type="button" class="chip" onClick={() => go(carName(brands, car.brand, m))}>{brands[car.brand].models[m].names.join(' / ')}</button>)}</div>
        )}
        {car && car.model >= 0 && !car.year && years.length > 1 && lines.length > 0 && (
          <p class="bycar__msg">Укажите год выпуска выше – останутся только подходящие рамки.</p>
        )}
        {lines.length > 0 && <div class="bycar__lines">{lines.map((l) => <LineCard key={`${asked}|${l.key}`} line={l} car={name} fitOf={fitOf} open={line === l.key} />)}</div>}
        {car && ((car.model >= 0 && !lines.length) || (car.model < 0 && !modelsIn.length)) && (
          <div class="bycar__none">
            <p>{car.year && years.length ? `На ${name} ${car.year} года готового комплекта в магазине нет. Есть на годы ${years[years.length - 1]}–${years[0]}.` : `Готового комплекта на ${name} в магазине нет.`} Пришлите фото панели – проверим рамку и назовём цену.</p>
            <a class="btn btn--accent" href={u('/contacts/')} data-lead={`Подбор магнитолы: ${asked}`} data-lead-title={`Подберём магнитолу на ${name}`} data-lead-car={`${name}${car.year ? ' ' + car.year : ''}`} data-lead-form="Подбор по авто">Подобрать по фото</a>
          </div>
        )}
        {lines.length > 0 && (
          <div class="bycar__none">
            <p>Не уверены, какая рамка у вас? Пришлите фото панели – проверим до покупки.</p>
            <a class="btn btn--ghost" href={u('/contacts/')} data-lead={`Подбор магнитолы: ${asked}`} data-lead-title={`Проверим рамку на ${name}`} data-lead-car={`${name}${car?.year ? ' ' + car.year : ''}`} data-lead-form="Подбор по авто">Проверить по фото</a>
          </div>
        )}
        {r && r.goods.length > 0 && (
          <section class="bycar__goods">{car && <h2>Аксессуары</h2>}<div class="grid">{r.goods.slice(0, 48).map((c) => <ProductCard card={c} href={href(c)} />)}</div></section>
        )}
        {r && !car && !r.goods.length && (
          <div class="bycar__none">
            <p>По запросу «{asked}» ничего не нашли. Напишите марку, модель и год или оставьте заявку – подберём сами.</p>
            <a class="btn btn--accent" href={u('/contacts/')} data-lead={`Подбор магнитолы: ${asked}`} data-lead-title="Подберём магнитолу под вашу машину" data-lead-form="Подбор по авто">Оставить заявку</a>
          </div>
        )}
      </div>
    </div>
  );
}
