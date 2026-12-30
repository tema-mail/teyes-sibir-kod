// Форма «Баллы и статусы» кабинета (islands/admin/BonusAdmin.tsx) – черновик и проверки, перенос BonusAdmin.tsx ALEX KROWN.
// Те же пределы, что у движка и у program.ts; скидки за сумму заказа у TEYES нет, есть сгорание баллов и «Приведи друга».
import type { Program } from './program';

export type Rules = Omit<Program, 'friend' | 'expireAfterDays'> & { expireAfterDays: number; friend: { enabled?: boolean; discountRub: number; inviterPercent: number; minSubtotalRub: number } };
export interface DraftLevel { id: string; title: string; fromRub: string; percent: string }
/** Черновик – текст, как набран: «7,» не должен превращаться в 7 посреди набора. */
export interface Draft { signupBonus: string; maxRedeemPercent: string; paymentDays: string; returnDays: string; expireAfterDays: string; friendOn: boolean; friendRub: string; friendPercent: string; levels: DraftLevel[] }

export const toDraft = (p: Rules): Draft => ({
  signupBonus: String(p.signupBonus), maxRedeemPercent: String(p.maxRedeemPercent), paymentDays: String(p.paymentDays), returnDays: String(p.returnDays),
  expireAfterDays: String(p.expireAfterDays), friendOn: p.friend.enabled !== false, friendRub: String(p.friend.discountRub), friendPercent: String(p.friend.inviterPercent),
  levels: p.levels.map((l) => ({ id: l.id, title: l.title, fromRub: String(l.fromRub), percent: String(l.percent) })),
});
const num = (v: string) => (v.trim() === '' ? NaN : Number(v.replace(',', '.').replace(/\s/g, '')));
/** Правила из черновика поверх прежних: чего в форме нет (этапы заказа, порог скидки другу), остаётся как было. */
export const toRules = (d: Draft, { friend: { enabled: _, ...friend }, ...was }: Rules): Rules => ({
  ...was, signupBonus: num(d.signupBonus), maxRedeemPercent: num(d.maxRedeemPercent),
  levels: d.levels.map((l) => ({ id: l.id, title: l.title.trim(), fromRub: num(l.fromRub), percent: num(l.percent) })),
  paymentDays: num(d.paymentDays), returnDays: num(d.returnDays), expireAfterDays: num(d.expireAfterDays),
  // включена – ключа enabled в файле нет, выключена – false
  friend: { ...(d.friendOn ? {} : { enabled: false }), ...friend, discountRub: num(d.friendRub), inviterPercent: num(d.friendPercent) },
});

const pct = (x: number) => Number.isFinite(x) && x >= 0 && x <= 100;
const whole = (x: number, from: number, to: number) => Number.isInteger(x) && x >= from && x <= to;
/* движок сравнивает пороги в копейках после округления – так же и здесь */
const kop = (rub: number) => Math.round(rub * 100);

/** Что не так – словами для владельца; пусто – можно сохранять. */
export function problems(p: Rules): string[] {
  const out: string[] = [];
  if (!pct(p.maxRedeemPercent)) out.push('Доля оплаты баллами – от 0 до 100 %');
  if (!whole(p.signupBonus, 0, 100_000)) out.push('Баллы за регистрацию – целое число от 0');
  if (!p.levels.length) out.push('Нужен хотя бы один статус');
  if (p.levels.length > 20) out.push('Статусов – не больше 20');
  if (p.levels[0] && kop(p.levels[0].fromRub) !== 0) out.push('Первый статус должен начинаться с 0 ₽');
  p.levels.forEach((l, i) => {
    const name = l.title ? `«${l.title}»` : `Статус ${i + 1}`, prev = p.levels[i - 1];
    if (!l.title) out.push(`${name}: нет названия`);
    if (l.title.length > 60) out.push(`${name}: название – до 60 знаков`);
    if (!pct(l.percent)) out.push(`${name}: процент – от 0 до 100`);
    if (!Number.isFinite(l.fromRub) || l.fromRub < 0 || l.fromRub > 100_000_000) out.push(`${name}: неверный порог`);
    else if (prev && !(kop(l.fromRub) > kop(prev.fromRub))) out.push(`${name}: порог должен быть больше, чем у «${prev.title}»`);
  });
  if (!whole(p.paymentDays, 1, 7)) out.push('Срок оплаты – от 1 до 7 дней');
  if (!whole(p.returnDays, 0, 365)) out.push('Баллы после выдачи – через 0–365 дней');
  if (!whole(p.expireAfterDays, 0, 3650)) out.push('Баллы сгорают – через 0–3650 дней (0 – не сгорают)');
  if (!whole(p.friend.discountRub, 1, 100_000)) out.push('Скидка другу – целое число рублей от 1');
  if (!pct(p.friend.inviterPercent) || p.friend.inviterPercent < 0.01) out.push('Баллы пригласившему – от 0,01 до 100 % (не нужна программа – выключите её)');
  return out;
}

/** Файл в том же виде, что в репозитории: статус – одной строкой, правки видны построчно. */
export const rulesText = (p: Rules) => JSON.stringify(p, null, 1)
  .replace(/\{\s+"id": ("[^"]*"),\s+"title": ("(?:[^"\\]|\\.)*"),\s+"fromRub": ([\d.]+),\s+"percent": ([\d.]+)\s+\}/g, '{ "id": $1, "title": $2, "fromRub": $3, "percent": $4 }')
  .replace(/("friend": )\{\s+([^}]*?)\s+\}/, (_, k, body) => `${k}{ ${body.replace(/,\s+/g, ', ')} }`) + '\n';
