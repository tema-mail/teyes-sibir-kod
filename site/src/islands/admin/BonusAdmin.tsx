import { useEffect, useState } from 'preact/hooks';
import { problems, rulesText, toDraft, toRules, type Draft, type DraftLevel, type Rules } from '../../lib/lk/programForm';
import GhConnect from './GhConnect';
import { buildOf, commit, getToken, humanError, readJson } from './gh';

// «Баллы и статусы» – перенос BonusAdmin.tsx админки ALEX KROWN. Правила лежат в site/src/data/loyalty.json: сохранение – коммит
// (как «Товары»), выкладка кладёт их и на сайт, и в магазин (deploy/stend/magazin/setka.sh). Проверки – lib/lk/programForm.ts.
const PATH = 'site/src/data/loyalty.json';
type Status = { kind: 'idle' | 'saving' | 'building' | 'done' | 'error'; text: string; sha?: string };
const val = (e: Event) => (e.target as HTMLInputElement).value;

export default function BonusAdmin({ initial }: { initial: Rules }) {
  const [saved, setSaved] = useState<Rules>(initial);
  const [d, setD] = useState<Draft>(toDraft(initial));
  const [connected, setConnected] = useState(false);
  const [connect, setConnect] = useState(false);
  const [status, setStatus] = useState<Status>({ kind: 'idle', text: '' });

  /* свежие правила – прямо из репозитория: собранный сайт отстаёт на время сборки */
  const reload = async () => {
    if (!getToken()) return;
    try {
      const fresh = await readJson<Rules>(PATH);
      setSaved(fresh);
      setD(toDraft(fresh));
      setConnected(true);
    } catch (e) {
      setStatus({ kind: 'error', text: `Не удалось загрузить свежие правила: ${humanError(e)}` });
    }
  };
  useEffect(() => { void reload(); }, []);

  /* ждём, пока правила выложатся на сайт и в магазин (как во вкладке «Товары») */
  useEffect(() => {
    if (status.kind !== 'building' || !status.sha) return;
    const { sha } = status, until = Date.now() + 15 * 60 * 1000;
    let stop = false, timer = 0;
    const tick = async () => {
      if (stop) return;
      const b = await buildOf(sha).catch(() => null);
      if (stop) return;
      if (b?.status === 'completed') {
        return setStatus(b.conclusion === 'success' ? { kind: 'done', text: 'Новые правила работают на сайте и в магазине' } : { kind: 'error', text: 'Выложить не получилось – напишите разработчику' });
      }
      if (Date.now() > until) return setStatus({ kind: 'error', text: 'Правка сохранена, но на сайте пока не видна – напишите разработчику' });
      timer = window.setTimeout(tick, 10_000);
    };
    timer = window.setTimeout(tick, 15_000);
    return () => { stop = true; clearTimeout(timer); };
  }, [status.kind, status.sha]);

  const rules = toRules(d, saved), errs = problems(rules);
  const changed = JSON.stringify(rules) !== JSON.stringify(saved);
  const set = (patch: Partial<Draft>) => setD({ ...d, ...patch });
  const setLevel = (i: number, patch: Partial<DraftLevel>) => set({ levels: d.levels.map((l, j) => (j === i ? { ...l, ...patch } : l)) });
  const field = (label: string, key: Exclude<keyof Draft, 'levels' | 'friendOn'>, hint?: string) => (
    <label class="f"><span>{label}{hint && <em>{hint}</em>}</span><input inputMode="decimal" value={d[key]} onInput={(e) => set({ [key]: val(e) })} /></label>
  );

  const save = async () => {
    if (!connected) return setConnect(true);
    setStatus({ kind: 'saving', text: 'Сохраняем…' });
    try {
      const sha = await commit(async (head) => {
        // правила в ветке уже не те, что открыты здесь (правили с другого устройства) – чужую правку не затираем
        if (JSON.stringify(await readJson<Rules>(PATH, head)) !== JSON.stringify(saved)) throw new Error('правила уже поменяли в другом окне – обновите страницу и повторите');
        return [{ path: PATH, text: rulesText(rules) }];
      },
        `Админка: правила баллов – до ${rules.maxRedeemPercent} % заказа, статусы ${rules.levels.map((l) => `${l.title} ${l.percent} %`).join(' / ')}`);
      setSaved(rules);
      setStatus({ kind: 'building', text: 'Сохранено. Сайт обновляется – обычно 3–5 минут', sha });
    } catch (e) {
      setStatus({ kind: 'error', text: `Не сохранилось: ${humanError(e)}` });
    }
  };
  const addLevel = () => {
    const last = rules.levels.at(-1);
    set({ levels: [...d.levels, { id: `level-${Date.now().toString(36)}`, title: 'Новый статус', fromRub: String((last?.fromRub || 0) + 100_000), percent: String(Math.min(100, (last?.percent || 0) + 1)) }] });
  };

  return (
    <>
      <div class={`sync sync--${connected ? 'on' : 'off'}`}>
        <span class="sync__dot" />
        <span>{connected ? 'Изменения попадают на сайт и в магазин' : 'Режим просмотра: чтобы сохранять, подключите ключ – тот же, что в «Товарах»'}</span>
        {status.kind !== 'idle' && <span class={`sync__st sync__st--${status.kind}`} role="status">{status.text}</span>}
        {!connected && <button type="button" class="btn" onClick={() => setConnect(true)}>Подключить сохранение</button>}
      </div>
      <div class="tools">
        <h1>Баллы и статусы</h1>
        <button type="button" class="btn" disabled={!changed} onClick={() => setD(toDraft(saved))}>Отменить изменения</button>
        <button type="button" class="btn primary" disabled={!changed || errs.length > 0 || status.kind === 'saving'} onClick={() => void save()}>Сохранить</button>
      </div>
      <p class="muted" style="margin:0 0 14px">Новые правила действуют на новые заказы. Уже оформленные считаются по правилам на день заказа.</p>
      {errs.length > 0 && <div class="gal__err" role="alert" style="margin:0 0 14px">{errs.map((x) => <div key={x}>{x}</div>)}</div>}

      <section class="panel">
        <h2>Баллы</h2>
        <div class="fgrid">
          {field('Сколько процентов заказа можно оплатить баллами', 'maxRedeemPercent')}
          {field('Баллы за регистрацию', 'signupBonus')}
          {field('Баллы сгорают через столько дней без покупок', 'expireAfterDays', '0 – не сгорают')}
          {field('Баллы за заказ – через сколько дней после выдачи', 'returnDays')}
        </div>
        <p class="muted" style="margin:12px 0 0">1 балл = 1 ₽. Покупатель сам решает, сколько баллов списать, но не больше этой доли заказа.</p>
      </section>

      <section class="panel">
        <h2>Статусы покупателя</h2>
        <p class="muted" style="margin:-4px 0 12px">Чем больше куплено за всё время, тем выше процент баллов с заказа. Первый статус – с первой покупки.</p>
        <div class="tw"><table class="vt vt--rules">
          <thead><tr><th>Название</th><th>Куплено от, ₽</th><th>Баллы с заказа, %</th><th /></tr></thead>
          <tbody>{d.levels.map((l, i) => (
            <tr key={l.id}>
              <td><input aria-label="Название" value={l.title} onInput={(e) => setLevel(i, { title: val(e) })} /></td>
              <td><input aria-label="Куплено от, ₽" inputMode="numeric" value={l.fromRub} disabled={i === 0} onInput={(e) => setLevel(i, { fromRub: val(e) })} /></td>
              <td><input aria-label="Баллы с заказа, %" inputMode="decimal" value={l.percent} onInput={(e) => setLevel(i, { percent: val(e) })} /></td>
              <td>{i > 0 && <button type="button" class="btn ghost" aria-label={`Убрать статус ${l.title}`} onClick={() => set({ levels: d.levels.filter((_, j) => j !== i) })}>Убрать</button>}</td>
            </tr>))}
          </tbody>
        </table></div>
        <button type="button" class="btn" style="margin-top:12px" onClick={addLevel}>Добавить статус</button>
      </section>

      <section class="panel">
        <h2>Приведи друга</h2>
        <label class="chk"><input type="checkbox" checked={d.friendOn} onChange={(e) => set({ friendOn: (e.target as HTMLInputElement).checked })} /> Программа включена</label>
        <div class="fgrid">
          {field('Скидка другу на первый заказ, ₽', 'friendRub')}
          {field('Баллы пригласившему, % от заказа друга', 'friendPercent')}
        </div>
      </section>

      <section class="panel">
        <h2>Оплата заказа</h2>
        <div class="fgrid">{field('Сколько ждать оплату, дней', 'paymentDays', 'от 1 до 7; потом заказ отменится, баллы вернутся')}</div>
      </section>
      {connect && <GhConnect onClose={() => setConnect(false)} onConnected={(ok) => { setConnected(ok); setConnect(false); if (ok) void reload(); }} />}
    </>
  );
}
