// Поле телефона форм на коде: флаг России и +7 стоят заранее, вводятся только 10 цифр (правила – lib/phone.ts).
// value и onChange – цифры номера без +7. maxLength не ставим: вставка «+7 (913) 111-22-33» длиннее 15 знаков, браузер
// обрезал бы её до маски и терял цифры (проверка 15.12) – лишнее срезает сама маска.
import { phoneDigits, phoneView } from '../lib/phone';

const Flag = () => (
  <svg class="phone__flag" width="20" height="14" viewBox="0 0 3 2" aria-hidden="true">
    <path fill="#fff" d="M0 0h3v2H0z" /><path fill="#0039a6" d="M0 .667h3v.666H0z" /><path fill="#d52b1e" d="M0 1.333h3V2H0z" />
  </svg>
);

export default function PhoneField({ value, onChange, invalid }: { value: string; onChange: (d: string) => void; invalid?: boolean }) {
  return (
    <span class="phone" aria-invalid={invalid ? 'true' : undefined}>
      <span class="phone__cc"><Flag />+7</span>
      <input type="tel" inputmode="numeric" autocomplete="tel" placeholder="(999) 123-45-67"
        aria-label="Телефон, 10 цифр после +7" aria-invalid={invalid ? 'true' : undefined} value={phoneView(value)}
        onInput={(e) => {
          const el = e.target as HTMLInputElement;
          const d = phoneDigits(el.value);
          el.value = phoneView(d); // лишняя цифра не задерживается в поле и при неизменном значении
          onChange(d);
        }} />
    </span>
  );
}
