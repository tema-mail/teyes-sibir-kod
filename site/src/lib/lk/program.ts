// Правила бонусной программы (src/data/loyalty.json) → настройки сервера магазина (движок shop-modules,
// `shop-cli.ts settings set tiers|bonus|orders|referral`). % → сотые доли ×100, ₽ → копейки ×100, балл = 100 копеек.
// Перенос с Doctor E (src/v1/loyalty-server.ts); скидок за сумму у TEYES нет.
export interface Program {
  signupBonus: number;
  maxRedeemPercent: number;
  levels: { id: string; title: string; fromRub: number; percent: number }[];
  paymentDays: number;
  returnDays: number;
  /** Этапы заказа сами через столько дней (shop-modules orders.autoAdvanceDays, 15.12.2026); нет или 0 – выключено. */
  autoAdvanceDays?: number;
  /** Баллы сгорают через столько дней без покупок; нет или 0 – не сгорают. */
  expireAfterDays?: number;
  /** «Приведи друга»: скидка другу в ₽ на первый заказ, процент пригласившему баллами. Нет или enabled: false – программа выключена. */
  friend?: { enabled?: boolean; discountRub: number; inviterPercent: number; minSubtotalRub: number };
}

/** Промокод, которым сервер проводит скидку другу: заводит `shop-cli.ts referral discount <₽> <КОД>`, из поля «Промокод» он не действует. */
export const FRIEND_PROMO = 'DRUG';
const bp = (percent: number) => String(Math.round(percent * 100));
const kop = (rub: number) => String(Math.round(rub * 100));

export function serverSettings(p: Program) {
  if (!p.levels.length) throw new Error('нет статусов');
  if (!(p.paymentDays >= 1 && p.paymentDays <= 7)) throw new Error('paymentDays вне 1–7');
  const auto = p.autoAdvanceDays ?? 0;
  if (!(Number.isInteger(auto) && auto >= 0 && auto <= 60)) throw new Error('autoAdvanceDays вне 0–60');
  return {
    tiers: { levels: p.levels.map((l) => ({ id: l.id, title: l.title, minSpend: kop(l.fromRub), cashbackBp: bp(l.percent) })), period: { kind: 'all' } },
    bonus: { pointValue: '100', maxRedeemBp: bp(p.maxRedeemPercent), expireAfterDays: p.expireAfterDays ? p.expireAfterDays : null, signupBonus: String(p.signupBonus), subscribeBonus: '0' },
    referral: p.friend ? { enabled: p.friend.enabled !== false, invitee: { kind: 'code', promoCode: FRIEND_PROMO }, inviter: { kind: 'percent', bp: bp(p.friend.inviterPercent) } } : null,
    orders: { paymentMinutes: p.paymentDays * 1440, returnDays: p.returnDays, baseCashbackBp: bp(p.levels[0].percent), paymentConfirmation: 'shop', ...(auto > 0 ? { autoAdvanceDays: auto } : {}) },
  };
}
