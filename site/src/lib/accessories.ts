// Раздел «Аксессуары Teyes» (Артём 30.12.2026): в разделе только камеры, 360, парктроники, регистраторы с DVR-блоком,
// микрофоны и датчики шин – «не надо никаких кабелей, рамок, переходников, пластин, матов, фильтров, климат-вставок».
// Остальное («Дополнительное оборудование») своей страницы не имеет – раздел снят с сайта 30.12.2026 (Артём: «вообще не нужен
// сейчас»); карточки и их адреса прежние, открываются по ссылке и из поиска.
type Item = { id: string; section: string; model: string; title: string };

/** Подразделы: адрес /store/accessories/<slug>/ ← тип товара (поле model, его ставит scripts/import_teyes_com_ru.py GROUPS). */
export const ACCESSORY_GROUPS = [
  { slug: 'cameras', name: 'Камеры заднего и переднего вида', types: ['Камеры заднего и переднего вида'] },
  { slug: 'cameras-360', name: 'Камеры 360', types: ['Камеры 360'] },
  { slug: 'parking-sensors', name: 'Парктроники', types: ['Парктроники'] },
  { slug: 'dashcams', name: 'Видеорегистраторы', types: ['Видеорегистраторы'] },
  { slug: 'microphones', name: 'Микрофоны', types: ['Микрофоны'] },
  { slug: 'tire-pressure', name: 'Датчики давления в шинах', types: ['Датчики давления в шинах'] },
] as const;

/** Тип подходящий, а сам товар – нет: коврики для калибровки 360 и карты памяти. */
const NOT_ACCESSORY = /^(?:маты|карта памяти)(?=\s)/i;

/** Подраздел товара или null – тогда товар идёт в «Дополнительное оборудование». Раздел camera – это камеры 360. */
export function accessoryGroup(p: Item): string | null {
  if (NOT_ACCESSORY.test(p.title)) return null;
  if (p.section === 'camera') return 'cameras-360';
  if (p.section !== 'accessories') return null;
  return ACCESSORY_GROUPS.find((g) => (g.types as readonly string[]).includes(p.model))?.slug ?? null;
}

/** Товары раздела (slug пустой) или подраздела: порядок подразделов – как в ACCESSORY_GROUPS, внутри – как в магазине.
 *  Тип проставлен у всех – по нему чипы каталога. */
export function accessories<T extends Item>(all: T[], slug = ''): T[] {
  return ACCESSORY_GROUPS.filter((g) => !slug || g.slug === slug)
    .flatMap((g) => all.filter((p) => accessoryGroup(p) === g.slug).map((p) => (p.model ? p : { ...p, model: g.types[0] })));
}

/** Всё из старого раздела, что в «Аксессуары» не вошло. */
export const extras = <T extends Item>(all: T[]): T[] => all.filter((p) => p.section === 'accessories' && !accessoryGroup(p));
