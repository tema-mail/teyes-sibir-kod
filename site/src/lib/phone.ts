// Телефон в формах на коде – только российский: +7 стоит в поле заранее, посетитель вводит 10 цифр и больше ввести не
// может (Артём 15.12.2026: «маску на номер… чисто РФ номера, флаг РФ и +7 сразу»).

/** Цифр после +7. */
export const PHONE_DIGITS = 10;

/** Ведущая 7 или 8 – код страны, а не часть номера: только если цифр больше 10 и за ней начало российского кода
 * (3, 4, 8, 9). Так «8 953…», «+7 953…», «8 812…» теряют код страны, а городской «812…» и «843…» вводится как есть. */
export const dropsCountry = (d: string) => d.length > PHONE_DIGITS && (d[0] === '7' || d[0] === '8') && /[3489]/.test(d[1]);

/** Цифры номера после +7 из того, что ввели, вставили или подставил браузер. */
export function phoneDigits(raw: string): string {
  let d = raw.replace(/\D/g, '');
  if (dropsCountry(d)) d = d.slice(1);
  return d.slice(0, PHONE_DIGITS);
}

/** Вид в поле по мере ввода: (953) 123-45-67. Без разделителя на хвосте – иначе Backspace по нему не стирал бы цифру. */
export function phoneView(d: string): string {
  if (!d) return '';
  const a = d.slice(0, 3), b = d.slice(3, 6), c = d.slice(6, 8), e = d.slice(8, 10);
  return `(${a}${b ? `) ${b}` : ''}${c ? `-${c}` : ''}${e ? `-${e}` : ''}`;
}

/** Место курсора в виде после n-й цифры: правка в середине номера не уводит курсор в конец. */
export function caretAfter(view: string, n: number): number {
  if (n <= 0) return view.indexOf('(') + 1;
  let seen = 0;
  for (let i = 0; i < view.length; i++) if (/\d/.test(view[i]) && ++seen === n) return i + 1;
  return view.length;
}

/** Ввод в поле: новые цифры и место курсора. raw – значение поля после нажатия, pos – курсор в нём. */
export function phoneInput(raw: string, pos: number): { digits: string; caret: number } {
  const all = raw.replace(/\D/g, '');
  let n = raw.slice(0, pos).replace(/\D/g, '').length;
  if (dropsCountry(all) && n > 0) n -= 1;
  const digits = phoneDigits(raw);
  return { digits, caret: caretAfter(phoneView(digits), Math.min(n, digits.length)) };
}

/** Backspace сразу за разделителем «) » или «-»: стираем цифру перед ним, а не разделитель. null – обычный Backspace. */
export function phoneBackspace(view: string, pos: number): { digits: string; caret: number } | null {
  if (pos <= 0 || /\d/.test(view[pos - 1])) return null;
  const n = view.slice(0, pos).replace(/\D/g, '').length;
  if (!n) return null;
  const d = view.replace(/\D/g, '');
  const digits = d.slice(0, n - 1) + d.slice(n);
  return { digits, caret: caretAfter(phoneView(digits), n - 1) };
}

/** Номер в заявку: +7 (953) 123-45-67; пусто, если цифр не 10. */
export const phoneFull = (d: string) => (d.length === PHONE_DIGITS ? `+7 ${phoneView(d)}` : '');
