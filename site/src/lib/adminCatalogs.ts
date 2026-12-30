// Каталоги магазина для раздела «Товары» админки – в том же порядке и вложенности, что на сайте (data/menu.json):
// Магнитолы Teyes, Комплекты Teyes (страница выбора марок: своих товаров нет, внутри все марки и «Без марки»),
// Камеры Teyes с Омывателями, Автозвук и т.д. Каталог без товаров тоже в списке – страница на сайте у него есть.
// Артём 15.12.2026: «все марки идут под Комплекты Teyes и их можно свернуть… тебе надо все завести, даже если там нет товаров».

export type CatNode = { key: string; name: string; slug?: string; children?: CatNode[] };
type MenuItem = { name: string; href: string };
type MenuSection = { title: string; href?: string; groups?: { name: string; items: MenuItem[] }[] };
type DataSection = { slug: string; name: string; country?: string };

const KITS = '/store/catalog';
/** Адрес меню → путь без подпапки копии и слеша на конце: /teyes-sibir-kod/store/camera/ → /store/camera. */
export const menuPath = (href: string) => href.replace(/^\/teyes-sibir-kod/, '').replace(/\/+$/, '') || '/';
/** Путь каталога → раздел товаров (section в products.json); у «Комплектов Teyes» раздела нет. */
export const slugOfPath = (path: string) =>
  path === '/store/catalog_teyes' ? 'teyes' : path === KITS ? undefined : path.split('/').pop();

/** Все разделы товаров ветки: свой и всех вложенных. */
export const slugsOf = (n: CatNode): string[] => [...(n.slug ? [n.slug] : []), ...(n.children || []).flatMap(slugsOf)];

export function catalogTree(menu: MenuSection[], data: DataSection[]): CatNode[] {
  const placed = new Set<string>();
  const leaf = (key: string, name: string, slug?: string): CatNode => { if (slug) placed.add(slug); return { key, name, slug }; };
  const tree = menu.map((s) => {
    const path = menuPath(s.href || '');
    const node = leaf(path, s.title, slugOfPath(path));
    const kids = (s.groups || []).flatMap((g) => g.items).map((i) => ({ path: menuPath(i.href), name: i.name }))
      .filter((i) => i.path !== path) // «Камеры Teyes» внутри «Камер Teyes» – тот же каталог, второй раз не нужен
      .map((i) => leaf(i.path, i.name, slugOfPath(i.path)));
    if (path === KITS) kids.sort((a, b) => a.name.localeCompare(b.name, 'ru'));
    return { ...node, children: kids };
  });
  const kits = tree.find((n) => n.key === KITS);
  const rest = data.filter((d) => !placed.has(d.slug));
  // марка из данных, которой нет в меню, – тоже в «Комплекты»; товары в корне комплектов (section 'catalog') – «Без марки»
  for (const d of rest) {
    if (d.slug === 'catalog') continue;
    const n = leaf(d.slug === 'teyes' ? '/store/catalog_teyes' : d.country ? `${KITS}/${d.slug}` : `/store/${d.slug}`, d.name, d.slug);
    if (kits && d.country) kits.children!.push(n); else tree.push({ ...n, children: [] });
  }
  if (kits && rest.some((d) => d.slug === 'catalog')) kits.children!.push(leaf(`${KITS}#bez-marki`, 'Без марки', 'catalog'));
  return tree.map((n) => (n.children!.length ? n : { key: n.key, name: n.name, slug: n.slug }));
}
