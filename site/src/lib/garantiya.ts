// Гарантия на оборудование Teyes – 3 года (Артём 30.12.2026: «да ставь 3 года везде»). Это срок на саму магнитолу;
// срок на установку и на сигнализации другой, сюда не входит. У трети товаров строка уже есть в данных Tilda –
// остальным магнитолам её добавляет карточка, чтобы не править 3 400 товаров руками и не расходиться с админкой.
export type Row = { title: string; value: string };
export const GARANTIYA: Row = { title: 'Гарантия', value: 'Официальная гарантия 3 года' };
const SERII = new Set(['CC2', 'CC3', 'CC3 2K', 'CC3L', 'CC4', 'CC4 PRO', 'CC4L', 'LUX ONE']);

export const isMagnitola = (model: string) => SERII.has((model || '').trim().toUpperCase().replace(/К/g, 'K'));

// text – описание товара: у 618 карточек срок уже написан в нём списком, второй раз не повторяем.
export function sGarantiey(model: string, rows: Row[], text = ''): Row[] {
  if (!isMagnitola(model) || rows.some((c) => /гарант/i.test(c.title)) || /гаранти[яи]\s+3\s+года/i.test(text)) return rows;
  return [...rows, GARANTIYA];
}
