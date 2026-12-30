// ЧПУ карточек товаров (Артём 15.12.2026: «меняй все ЧПУ, чтобы были нормальные URL по карте сайта»).
// Адрес = раздел + имя из названия по-английски: /store/catalog/dacia/teyes-cc3l-dacia-duster-2010-2017.
// Без «tproduct» и номера Tilda; «Штатная магнитола» в адрес не идёт – это сказано разделом и заголовком.
// Слова – по-английски, транслит – только для того, чего нет в словаре (правило владельца 28.10.2026).
// Адрес задаётся один раз при заведении товара и хранится в products.json (path): правка названия его не меняет.

/** Сначала фразы (порядок важен), потом отдельные слова. Пустая строка – слово в адрес не идёт. */
const PHRASES: [RegExp, string][] = [
  [/^\s*штатная магнитола\s*/, ' '],
  [/правый руль/g, ' rhd '], [/левый руль/g, ' lhd '],
  [/кноп(?:ками|кой|ки|ок) на руле/g, ' steering-buttons '],
  [/кругового обзора/g, ' 360-view '], [/заднего вида/g, ' rear-view '], [/переднего вида/g, ' front-view '],
  [/карта памяти/g, ' memory-card '], [/защитное стекло/g, ' screen-protector '],
  [/голосовой помощник/g, ' voice-assistant '], [/датчики давления в шинах/g, ' tpms '],
  [/система охраны/g, ' security-system '], [/фильтр от помех/g, ' noise-filter '], [/в стиле/g, ' style '],
];
const WORDS: Record<string, string> = {
  авто: '', автомагнитолы: 'car-stereo', аналоговая: 'analog', аналоговый: 'analog', антенна: 'antenna', без: 'no',
  белые: 'white', белый: 'white', блок: 'unit', боковая: 'side', в: '', версия: 'version', вида: 'view',
  видеорегистратор: 'dashcam', внешний: 'external', внутренние: 'internal', вставка: 'insert', выносной: 'remote',
  глянец: 'glossy', голосовой: 'voice', гу: 'head-unit', давления: 'pressure', датчик: 'sensor', датчики: 'sensors',
  датчиков: 'sensors', деф: 'vents', дефлекторы: 'vents', диагностический: 'diagnostic', дистанционного: 'remote',
  для: 'for', дюймов: 'inch', европа: 'europe', заднего: 'rear', задние: 'rear', задняя: 'rear', защитное: 'protective',
  и: 'and', из: 'from', к: 'for', кабель: 'cable', калибровки: 'calibration', камер: 'cameras', камера: 'camera',
  камеры: 'cameras', карта: 'card', квадратные: 'square', китай: 'china', клим: 'climate', кнопка: 'button',
  кнопками: 'buttons', кнопки: 'buttons', кнопок: 'buttons', комплект: 'kit', конд: 'ac', кондиционером: 'ac',
  крепление: 'mount', круглые: 'round', кругового: '360', левая: 'left', левый: 'left', м: 'm', магнитола: 'head-unit',
  магнитолы: 'head-unit', маты: 'mats', месяцев: 'months', микрофон: 'microphone', мультимедиа: 'multimedia',
  мультируль: 'multi-wheel', на: '', набора: 'set', накладка: 'cover', неограниченного: 'unlimited', обзора: 'view',
  от: '', офлайн: 'offline', охраны: 'security', памяти: 'memory', парковочный: 'parking', парктроники: 'parking-sensors',
  переднего: 'front', передние: 'front', передняя: 'front', пластины: 'plates', под: 'for', подключения: 'connection',
  поколение: 'gen', пользования: 'use', помех: 'noise', помощник: 'assistant', правая: 'right', правый: 'right',
  провода: 'wire', прямой: 'straight', раздельный: 'separate', разъем: 'connector', руле: 'wheel', руль: 'wheel',
  рынок: 'market', с: 'with', серая: 'grey', сервиса: 'service', серебристые: 'silver', серебристый: 'silver',
  серии: 'series', серые: 'grey', серый: 'grey', система: 'system', системы: 'system', сканер: 'scanner',
  скрытый: 'hidden', слот: 'slot', стекло: 'glass', стиле: 'style', сша: 'usa', тип: 'type', только: 'only',
  торпедо: 'dashboard', угловой: 'angled', удлинитель: 'extension', универсальная: 'universal', управления: 'control',
  усилителя: 'amplifier', установки: 'installation', фильтр: 'filter', цифровая: 'digital', цифровой: 'digital',
  цифровые: 'digital', цифровых: 'digital', черные: 'black', черный: 'black', шинах: 'tires', шт: 'pcs',
  штатная: 'oem', штука: 'pc',
};
const TR: Record<string, string> = {
  а: 'a', б: 'b', в: 'v', г: 'g', д: 'd', е: 'e', ё: 'e', ж: 'zh', з: 'z', и: 'i', й: 'y', к: 'k', л: 'l', м: 'm',
  н: 'n', о: 'o', п: 'p', р: 'r', с: 's', т: 't', у: 'u', ф: 'f', х: 'kh', ц: 'ts', ч: 'ch', ш: 'sh', щ: 'shch',
  ъ: '', ы: 'y', ь: '', э: 'e', ю: 'yu', я: 'ya',
};
/** Русские буквы, похожие на латинские. */
const LOOKALIKE: Record<string, string> = { а: 'a', в: 'b', е: 'e', к: 'k', м: 'm', н: 'h', о: 'o', р: 'p', с: 'c', т: 't', у: 'y', х: 'x' };
/** Длиннее не делаем: обрезаем по границе слова. */
export const SLUG_MAX = 120;

/** Имя товара в адресе: «Штатная магнитола Teyes CC3L Dacia Duster 2010 - 2017» → teyes-cc3l-dacia-duster-2010-2017. */
export function productSlug(title: string): string {
  let s = ' ' + title.toLowerCase().replace(/ё/g, 'е') + ' ';
  for (const [re, to] of PHRASES) s = s.replace(re, to);
  // словарь – только для отдельного слова. Русская буква внутри латиницы – опечатка набора («2К», «Toyota ВB»):
  // берём похожую латинскую (к → k, в → b), а не «к» → «for»
  const tr = (w: string, map: Record<string, string>) => w.split('').map((c) => map[c] ?? TR[c] ?? c).join('');
  s = s.replace(/[а-я]+/g, (w, at: number) => {
    const alone = !/[a-z0-9]/.test(s[at - 1] ?? '') && !/[a-z0-9]/.test(s[at + w.length] ?? '');
    return alone ? (w in WORDS ? ` ${WORDS[w]} ` : tr(w, {})) : tr(w, LOOKALIKE);
  });
  s = s.replace(/[^a-z0-9]+/g, '-').replace(/^-+|-+$/g, '');
  if (s.length > SLUG_MAX) {
    const cut = s.slice(0, SLUG_MAX + 1);
    s = cut.includes('-') ? cut.replace(/-[^-]*$/, '') : cut.slice(0, SLUG_MAX);
  }
  return s || 'item';
}

/** Раздел карточки в адресе по разделу админки: марка → /store/catalog/<марка>, teyes → /store/catalog_teyes. */
export function sectionPrefix(section: string): string {
  return section === 'teyes' ? '/store/catalog_teyes' : section === 'catalog' ? '/store/catalog'
    : section === 'accessories' ? '/store/accessories' : section === 'camera' ? '/store/camera' : section === 'signaling' ? '/store/signaling' : `/store/catalog/${section}`;
}

/** Полный адрес; занятый адрес (другой товар с тем же именем в разделе) получает -2, -3… */
export function productPath(prefix: string, title: string, taken: Set<string>): string {
  const base = `${prefix}/${productSlug(title)}`;
  let p = base;
  for (let i = 2; taken.has(p); i++) p = `${base}-${i}`;
  return p;
}
