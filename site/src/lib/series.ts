// CC3L в таблице производителя нет, а в магазине это самая частая серия (935 комплектов). Колонку собираем из характеристик
// её же карточек (data/products.json); чего в карточках нет – пусто, в сравнении будет «–», а не догадка.
type Series = { models: string[]; groups: { title: string; rows: string[][] }[] };
const CC3L: Record<string, string> = {
  'Название': 'UMS8581A', 'Система': 'Android 10', 'Объём, ГБ': '4/32, 4/64', 'Разрешение': '1280×720', 'Размер': '9" / 10"',
  'CarPlay и Android Auto': 'есть', 'Wi-Fi': 'Wi-Fi 5', 'Спутники': 'одночастотный L1', 'Гироскоп': 'нет',
};
export const withCc3l = (s: Series): Series => ({
  models: [...s.models, 'CC3L'], groups: s.groups.map((g) => ({ title: g.title, rows: g.rows.map((r) => [...r, CC3L[r[0]] || '']) })),
});
