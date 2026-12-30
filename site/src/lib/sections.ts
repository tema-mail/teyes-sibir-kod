// Разделы магазина, где товар – не магнитола под машину. Один список на весь сайт: новый раздел (автозвук, доводчики)
// добавляется сюда, и подбор, сравнение, адреса и промокоды узнают о нём сами.
export const GOODS = ['accessories', 'camera', 'signaling'];
export const isGoods = (section: string) => GOODS.includes(section);
/** Комплект под конкретную машину: раздел марки или «Без марки», не голая магнитола и не допы. */
export const isKit = (section: string) => section !== 'teyes' && !isGoods(section);
/** Подпись над названием карточки: у магнитол – серия Teyes, у сигнализаций – чем управляют. */
export const modelLabel = (path: string, model: string) => (path.startsWith('/store/signaling/') ? model : `Teyes ${model}`);
