// «Страницы сайта» в кабинете: все страницы сайта деревом по разделам (Артём 15.12.2026): Главная отдельно, дальше
// сворачиваемые Сервис, Магазин (марки – каталоги второго порядка внутри «Комплектов Teyes»), Блог, Наши работы,
// Компания, Юридические, Технические. Дерево собирает боевая сборка (scripts/derevo_stranits.py → stranitsy.json).
// Ветка рисуется только раскрытой: в дереве ~4 200 узлов.
import { useEffect, useState } from 'preact/hooks';

export type TreeNode = { n: string; u: string | null; k: string; c: TreeNode[]; id?: string; img?: string; price?: number; f?: boolean; hidden?: boolean };
type Props = { src: string; site: string; edit: string; imgBase: string };

const rub = (n: number) => new Intl.NumberFormat('ru-RU').format(Math.round(n)) + ' ₽';
/** Страниц в ветке: сам узел с адресом и все потомки с адресом. */
const count = (n: TreeNode): number => n.c.reduce((s, c) => s + (c.u ? 1 : 0) + count(c), 0);
const products = (n: TreeNode): number => n.c.reduce((s, c) => s + (c.k === 'Карточка товара' ? 1 : 0) + products(c), 0);
const hiddenProducts = (n: TreeNode): number => n.c.reduce((s, c) => s + (c.k === 'Карточка товара' && c.hidden ? 1 : 0) + hiddenProducts(c), 0);
const num = (n: number) => new Intl.NumberFormat('ru-RU').format(n);

function Row({ node, depth, p, kids }: { node: TreeNode; depth: number; p: Props; kids?: number }) {
  const pad = { paddingLeft: `${depth * 22}px` };
  const link = node.u && !node.hidden;
  const prod = node.k === 'Карточка товара';
  return (
    <>
      {node.img ? <img class="thumb" src={p.imgBase + node.img} alt="" loading="lazy" /> : <span></span>}
      <div style={pad}>
        <span class="pname">{kids !== undefined && <i class="caret"></i>}{node.n}{node.hidden && <span class="chip" style="margin-left:8px">скрыт</span>}</span>
        {kids !== undefined && <div class="muted" style="font-size:12px">{kids ? `${kids} стр.` : 'пусто'}{products(node) ? ` · товаров ${products(node)}` : ''}</div>}
        {prod && <div class="muted" style="font-size:12px">{node.price ? (node.f ? 'от ' : '') + rub(node.price) + ' · ' : ''}<a href={p.edit + '#' + node.id}>изменить</a></div>}
      </div>
      {link ? <a class="purl" href={p.site + node.u} target="_blank" rel="noopener">{node.u}</a>
        : <span class="purl muted">{node.hidden ? 'нет на сайте' : node.u ? node.u : ''}</span>}
      <span class="pkind">{node.k}</span>
    </>
  );
}

function Branch({ node, depth, p }: { node: TreeNode; depth: number; p: Props }) {
  const [open, setOpen] = useState(false);
  if (!node.c.length && node.u) {
    return <div class="prow"><Row node={node} depth={depth} p={p} /></div>;
  }
  return (
    <details class="pcat" onToggle={(e) => setOpen((e.currentTarget as HTMLDetailsElement).open)}>
      <summary class="prow"><Row node={node} depth={depth} p={p} kids={count(node)} /></summary>
      {open && node.c.map((c) => <Branch node={c} depth={depth + 1} p={p} />)}
    </details>
  );
}

export default function PagesTree(p: Props) {
  const [tree, setTree] = useState<TreeNode[] | null>(null);
  const [err, setErr] = useState('');
  useEffect(() => {
    fetch(p.src, { cache: 'no-cache' })
      .then((r) => (r.ok ? r.json() : Promise.reject(new Error(String(r.status)))))
      .then(setTree)
      .catch((e) => setErr(String(e.message || e)));
  }, []);
  if (err) return <div class="prow"><span></span><span class="muted">Дерево страниц собирается при выкладке сайта – здесь его нет (ответ {err}).</span></div>;
  if (!tree) return <div class="prow"><span></span><span class="muted">Загружаю страницы…</span></div>;
  const total = tree.reduce((s, t) => s + (t.u ? 1 : 0) + count(t), 0);
  const prod = tree.reduce((s, t) => s + products(t), 0);
  const hid = tree.reduce((s, t) => s + hiddenProducts(t), 0);
  return (
    <>
      {/* Артём 15.12: над Главной – сколько страниц (каталоги входят) и отдельно сколько товаров */}
      <div class="ptotal">
        <span>Страниц <b>{num(total - prod)}</b> <i>вместе с каталогами</i></span>
        <span>Товаров <b>{num(prod)}</b>{hid > 0 && <i>из них скрыто {num(hid)}</i>}</span>
      </div>
      {tree.map((t) => (t.u === '/' ? <div class="prow"><Row node={t} depth={0} p={p} /></div> : <Branch node={t} depth={0} p={p} />))}
    </>
  );
}
