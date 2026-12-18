import { describe, it, expect } from 'vitest';
import { delayMs, RetryPolicy } from './flow_retry';
import { ReadyQueue, QueueItem } from './flow_queue';
import { History, replay, HistoryEvent } from './flow_history';
import { summary, stepStats, criticalPath } from './flow_report';
import { evaluate, names, ExprError, Vars } from './flow_expr';
import { parseDefinition, order, DefinitionError } from './flow_definition';
import { Engine } from './flow_engine';

const se = (seq: number, at: number, runId: string, type: string, stepId: string | null, attempt: number | null, reason: string | null = null): HistoryEvent =>
  ({ seq, at, runId, type, stepId, attempt, reason });

const item = (runId: string, stepId: string, priority: number, readyAt: number): QueueItem =>
  ({ runId, stepId, priority, readyAt });

describe('flow_expr: ifade dili', () => {
  const Q = String.fromCharCode(39);
  const BS = String.fromCharCode(92);
  const errOf = (f: () => unknown): ExprError => {
    try {
      f();
    } catch (e) {
      if (e instanceof ExprError) return e;
      throw e;
    }
    throw new Error('hata bekleniyordu');
  };

  it('sayi sabitleri 12 ve 1.5 olarak degerlenir', () => {
    expect(evaluate('12', {})).toBe(12);
    expect(evaluate('1.5', {})).toBe(1.5);
  });

  it('true, false ve null sabitleri kendi degerlerini verir', () => {
    expect(evaluate('true', {})).toBe(true);
    expect(evaluate('false', {})).toBe(false);
    expect(evaluate('null', {})).toBeNull();
  });

  it('tek tirnakli metin sabiti icindeki kacis dizilerini cozer', () => {
    expect(evaluate(`${Q}it${BS}${Q}s${Q}`, {})).toBe('it' + Q + 's');
    expect(evaluate(`${Q}a${BS}${BS}b${Q}`, {})).toBe('a' + BS + 'b');
  });

  it('nokta ile baglanan ad nesnenin alanini okur (steps.build.output)', () => {
    const vars: Vars = { steps: { build: { output: 7 } } };
    expect(evaluate('steps.build.output', vars)).toBe(7);
  });

  it('bulunmayan ad ve nesnede olmayan yol null verir', () => {
    expect(evaluate('missing', {})).toBeNull();
    expect(evaluate('a.b', { a: { c: 1 } })).toBeNull();
  });

  it('ad yalnizca nesnenin kendi alanlarini okur (toString null verir)', () => {
    expect(evaluate('toString', {})).toBeNull();
  });

  it('degeri nesne olan ad null verir', () => {
    expect(evaluate('steps.build', { steps: { build: { output: 1 } } })).toBeNull();
  });

  it('carpma ve bolme toplamadan once gelir (1 + 2 * 3 = 7, (1 + 2) * 3 = 9)', () => {
    expect(evaluate('1 + 2 * 3', {})).toBe(7);
    expect(evaluate('(1 + 2) * 3', {})).toBe(9);
  });

  it('ve (&&) veya (||) den once gelir (true || false && false sonucu true)', () => {
    expect(evaluate('true || false && false', {})).toBe(true);
    expect(evaluate('(true || false) && false', {})).toBe(false);
  });

  it('tekli ! ve eksi carpmadan once gelir (-2 * 3 = -6, !true || true sonucu true)', () => {
    expect(evaluate('-2 * 3', {})).toBe(-6);
    expect(evaluate('!true || true', {})).toBe(true);
  });

  it('toplama, cikarma, carpma ve bolme soldan saga islenir (1 - 2 - 3 = -4, 8 / 4 / 2 = 1)', () => {
    expect(evaluate('1 - 2 - 3', {})).toBe(-4);
    expect(evaluate('8 / 4 / 2', {})).toBe(1);
  });

  it('karsilastirma zincirlenemez: 1 < 2 < 3 ExprError verir ve konum 6 dir', () => {
    const e = errOf(() => evaluate('1 < 2 < 3', {}));
    expect(e).toBeInstanceOf(ExprError);
    expect(e.position).toBe(6);
  });

  it('toplama iki sayiyi toplar ve iki metni birlestirir (1 + 2 = 3, metin + metin)', () => {
    expect(evaluate('1 + 2', {})).toBe(3);
    expect(evaluate(`${Q}a${Q} + ${Q}b${Q}`, {})).toBe('ab');
  });

  it('toplama sayi ile metni karistirinca ExprError verir (konum -1)', () => {
    expect(errOf(() => evaluate(`${Q}a${Q} + 1`, {})).position).toBe(-1);
  });

  it('carpma, bolme ve tekli eksi yalniz sayi alir, diger tiplerde ExprError verir (konum -1)', () => {
    expect(errOf(() => evaluate(`${Q}2${Q} * 3`, {})).position).toBe(-1);
    expect(errOf(() => evaluate(`-${Q}a${Q}`, {})).position).toBe(-1);
  });

  it('kucuktur ve buyuktur karsilastirmalari iki sayi ya da iki metin alir', () => {
    expect(evaluate('1 < 2', {})).toBe(true);
    expect(evaluate(`${Q}abc${Q} < ${Q}abd${Q}`, {})).toBe(true);
    expect(evaluate('2 >= 2', {})).toBe(true);
    expect(evaluate('3 <= 2', {})).toBe(false);
  });

  it('karsilastirma sayi ile metni ya da boolean degerleri karsilastirinca ExprError verir (konum -1)', () => {
    expect(errOf(() => evaluate(`1 < ${Q}a${Q}`, {})).position).toBe(-1);
    expect(errOf(() => evaluate('true < false', {})).position).toBe(-1);
  });

  it('esitlik ve esit degil tur donusturmeden karsilastirir (1 == 1.0 dogru, sayi ile metin esit degil)', () => {
    expect(evaluate('1 == 1.0', {})).toBe(true);
    expect(evaluate(`1 == ${Q}1${Q}`, {})).toBe(false);
    expect(evaluate(`${Q}a${Q} != ${Q}b${Q}`, {})).toBe(true);
  });

  it('mantik islemleri yalniz boolean alir, diger tiplerde ExprError verir (konum -1)', () => {
    expect(errOf(() => evaluate('1 && true', {})).position).toBe(-1);
    expect(errOf(() => evaluate('!1', {})).position).toBe(-1);
  });

  it('ve ve veya sonucu belirleyen sag tarafi degerlendirmez', () => {
    expect(evaluate('false && 1 / 0 == 1', {})).toBe(false);
    expect(evaluate('true || 1 / 0 == 1', {})).toBe(true);
  });

  it('ve ve veya sag taraf degerlendirilince tip hatasi verir (true && 1 icin konum -1)', () => {
    expect(errOf(() => evaluate('true && 1', {})).position).toBe(-1);
  });

  it('sifira bolme ExprError verir (konum -1)', () => {
    expect(errOf(() => evaluate('1 / 0', {})).position).toBe(-1);
  });

  it('metin erken biterse sozdizimi konumu metnin uzunlugudur (1 + icin 3)', () => {
    expect(errOf(() => evaluate('1 +', {})).position).toBe(3);
  });

  it('kapanmayan tirnakta sozdizimi konumu acilis tirnaginin yeridir (acik tirnakli 1 + icin 4)', () => {
    expect(errOf(() => evaluate(`1 + ${Q}abc`, {})).position).toBe(4);
  });

  it('beklenmeyen karakter ya da sozcugun sozdizimi konumu 0 tabanlidir (1 @ 2 ve 1 2 icin 2)', () => {
    expect(errOf(() => evaluate('1 @ 2', {})).position).toBe(2);
    expect(errOf(() => evaluate('1 2', {})).position).toBe(2);
  });

  it('sozdizimi hatasi kisa devreyle gizlenmez (true || 1 < 2 < 3 icin 14, false && (1 + icin 13)', () => {
    expect(errOf(() => evaluate('true || 1 < 2 < 3', {})).position).toBe(14);
    expect(errOf(() => evaluate('false && (1 +', {})).position).toBe(13);
  });

  it('names ad listesini tekrarsiz ve artan sirada verir', () => {
    expect(names('steps.build.output == 1 && input.n > 1 && input.n < 9')).toEqual(['input.n', 'steps.build.output']);
    expect(names('b || a || b')).toEqual(['a', 'b']);
  });

  it('names sabit ifadede bos liste verir', () => {
    expect(names('1 + 2')).toEqual([]);
  });

  it('names sozdizimi hatasinda ExprError firlatir (1 + icin konum 3)', () => {
    expect(errOf(() => names('1 +')).position).toBe(3);
  });
});

describe('delayMs', () => {
  const p: RetryPolicy = { maxAttempts: 5, baseMs: 100, factor: 2, maxMs: 0 };

  it('baseMs ve factor ile ustel artan bekleme suresi verir (100, 200, 400, 800)', () => {
    expect(delayMs(p, 1)).toBe(100);
    expect(delayMs(p, 2)).toBe(200);
    expect(delayMs(p, 3)).toBe(400);
    expect(delayMs(p, 4)).toBe(800);
  });

  it('attempt maxAttempts degerine esit olunca null doner', () => {
    expect(delayMs(p, 5)).toBeNull();
  });

  it('attempt maxAttempts degerinden bir kucukse hala bir sure doner', () => {
    expect(delayMs(p, 4)).toBe(800);
  });

  it('maxAttempts 1 ise ilk basarisizlik icin null doner', () => {
    expect(delayMs({ maxAttempts: 1, baseMs: 100, factor: 2, maxMs: 0 }, 1)).toBeNull();
  });

  it('sonuc asagi yuvarlanir (baseMs 7, factor 1.5, attempt 2 icin 10)', () => {
    expect(delayMs({ maxAttempts: 3, baseMs: 7, factor: 1.5, maxMs: 0 }, 2)).toBe(10);
  });

  it('sonuc maxMs ile sinirlanir (500)', () => {
    const capped: RetryPolicy = { maxAttempts: 10, baseMs: 100, factor: 2, maxMs: 500 };
    expect(delayMs(capped, 3)).toBe(400);
    expect(delayMs(capped, 4)).toBe(500);
    expect(delayMs(capped, 9)).toBe(500);
  });

  it('hesaplanan sure maxMs ile tam esitse maxMs doner (400)', () => {
    expect(delayMs({ maxAttempts: 10, baseMs: 100, factor: 2, maxMs: 400 }, 3)).toBe(400);
  });

  it('maxMs 0 ise ust sinir yoktur', () => {
    expect(delayMs({ maxAttempts: 10, baseMs: 100, factor: 2, maxMs: 0 }, 9)).toBe(25600);
  });

  it('baseMs 0 ise her deneme icin 0 doner', () => {
    expect(delayMs({ maxAttempts: 3, baseMs: 0, factor: 2, maxMs: 0 }, 1)).toBe(0);
    expect(delayMs({ maxAttempts: 3, baseMs: 0, factor: 2, maxMs: 0 }, 2)).toBe(0);
  });

  it('attempt 0 icin RangeError firlatir', () => {
    expect(() => delayMs(p, 0)).toThrow(RangeError);
  });

  it('attempt negatif icin RangeError firlatir', () => {
    expect(() => delayMs(p, -1)).toThrow(RangeError);
  });

  it('attempt tam sayi degilse RangeError firlatir (1.5)', () => {
    expect(() => delayMs(p, 1.5)).toThrow(RangeError);
  });
});

describe('summary', () => {
  it('bitmis kosu icin state done, startedAt, endedAt ve durationMs (350 - 100 = 250) doner', () => {
    const evs = [se(1, 100, 'R1', 'run_started', null, null), se(2, 200, 'R1', 'step_started', 'a', 1), se(3, 350, 'R1', 'run_done', null, null)];
    expect(summary(evs, 'R1')).toEqual({ state: 'done', startedAt: 100, endedAt: 350, durationMs: 250, retries: 0, skipped: [] });
  });

  it('bitmemis kosuda state running, endedAt ve durationMs null olur', () => {
    const evs = [se(1, 100, 'R1', 'run_started', null, null), se(2, 200, 'R1', 'step_started', 'a', 1)];
    const s = summary(evs, 'R1');
    expect(s.state).toBe('running');
    expect(s.endedAt).toBeNull();
    expect(s.durationMs).toBeNull();
  });

  it('run_failed olaylı kosunun state degeri failed olur', () => {
    const evs = [se(1, 100, 'R1', 'run_started', null, null), se(2, 150, 'R1', 'run_failed', null, null)];
    expect(summary(evs, 'R1').state).toBe('failed');
  });

  it('retries yalniz o kosunun step_retry olaylarinin sayisidir (2)', () => {
    const evs = [
      se(1, 0, 'R1', 'run_started', null, null),
      se(2, 1, 'R1', 'step_retry', 'a', 1, 'x'),
      se(3, 2, 'R2', 'step_retry', 'a', 1, 'y'),
      se(4, 3, 'R1', 'step_retry', 'a', 2, 'x'),
      se(5, 4, 'R1', 'run_done', null, null),
    ];
    expect(summary(evs, 'R1').retries).toBe(2);
  });

  it('skipped atlanan adimlarin id lerini artan sirada doner', () => {
    const evs = [
      se(1, 0, 'R1', 'run_started', null, null),
      se(2, 1, 'R1', 'step_skipped', 'c', null),
      se(3, 2, 'R1', 'step_skipped', 'a', null),
      se(4, 3, 'R1', 'run_done', null, null),
    ];
    expect(summary(evs, 'R1').skipped).toEqual(['a', 'c']);
  });

  it('bilinmeyen kosu icin summary RangeError firlatir', () => {
    const evs = [se(1, 0, 'R1', 'run_started', null, null)];
    expect(() => summary(evs, 'R9')).toThrow(RangeError);
  });
});

describe('stepStats', () => {
  it('step_done sayisi ve failures (step_retry + step_failed) dogru sayilir; avgMs 20, p95Ms 30 doner', () => {
    const evs = [
      se(1, 0, 'R1', 'step_started', 'a', 1),
      se(2, 10, 'R1', 'step_done', 'a', 1),
      se(3, 20, 'R1', 'step_started', 'a', 2),
      se(4, 25, 'R1', 'step_retry', 'a', 2, 'x'),
      se(5, 30, 'R1', 'step_started', 'a', 3),
      se(6, 60, 'R1', 'step_done', 'a', 3),
    ];
    expect(stepStats(evs)).toEqual([{ stepId: 'a', done: 2, failures: 1, avgMs: 20, p95Ms: 30 }]);
  });

  it('avgMs yarim yukari yuvarlanir (1.5 icin 2)', () => {
    const evs = [
      se(1, 0, 'R1', 'step_started', 'a', 1),
      se(2, 1, 'R1', 'step_done', 'a', 1),
      se(3, 0, 'R2', 'step_started', 'a', 1),
      se(4, 2, 'R2', 'step_done', 'a', 1),
    ];
    const st = stepStats(evs)[0];
    expect(st.avgMs).toBe(2);
    expect(st.p95Ms).toBe(2);
  });

  it('yirmi denemede p95Ms 19 ve avgMs 11 doner', () => {
    const evs: HistoryEvent[] = [];
    let seq = 1;
    for (let i = 1; i <= 20; i++) {
      evs.push(se(seq++, 0, 'R' + i, 'step_started', 'a', 1));
      evs.push(se(seq++, i, 'R' + i, 'step_done', 'a', 1));
    }
    const st = stepStats(evs)[0];
    expect(st.p95Ms).toBe(19);
    expect(st.avgMs).toBe(11);
  });

  it('hic done olmayan adimda avgMs ve p95Ms null olur', () => {
    const evs = [se(1, 0, 'R1', 'step_started', 'a', 1), se(2, 5, 'R1', 'step_failed', 'a', 1, 'x')];
    expect(stepStats(evs)).toEqual([{ stepId: 'a', done: 0, failures: 1, avgMs: null, p95Ms: null }]);
  });

  it('sonuc stepId ye gore artan siralanir', () => {
    const evs = [
      se(1, 0, 'R1', 'step_started', 'b', 1),
      se(2, 1, 'R1', 'step_done', 'b', 1),
      se(3, 0, 'R1', 'step_started', 'a', 1),
      se(4, 1, 'R1', 'step_done', 'a', 1),
    ];
    expect(stepStats(evs).map(s => s.stepId)).toEqual(['a', 'b']);
  });

  it('yalniz step_started olan adimlar sonuca girer', () => {
    const evs = [se(1, 0, 'R1', 'step_ready', 'c', null), se(2, 0, 'R1', 'step_started', 'a', 1)];
    expect(stepStats(evs).map(s => s.stepId)).toEqual(['a']);
  });
});

describe('ReadyQueue', () => {
  it('bos kuyrukta pop null doner ve size 0, nextAt null', () => {
    const q = new ReadyQueue();
    expect(q.pop(1000)).toBeNull();
    expect(q.size()).toBe(0);
    expect(q.nextAt()).toBeNull();
  });

  it('readyAt simdiki zamandan buyuk olan oge pop ile donmez', () => {
    const q = new ReadyQueue();
    q.push(item('R1', 'a', 5, 2000));
    expect(q.pop(1000)).toBeNull();
    expect(q.size()).toBe(1);
  });

  it('readyAt tam olarak now degerine esitse oge hazirdir', () => {
    const q = new ReadyQueue();
    q.push(item('R1', 'a', 1, 1000));
    expect(q.pop(1000)?.stepId).toBe('a');
  });

  it('hazir ogeler arasinda en yuksek priority secilir', () => {
    const q = new ReadyQueue();
    q.push(item('R1', 'low', 1, 0));
    q.push(item('R1', 'high', 9, 0));
    q.push(item('R1', 'mid', 5, 0));
    expect(q.pop(0)?.stepId).toBe('high');
    expect(q.pop(0)?.stepId).toBe('mid');
    expect(q.pop(0)?.stepId).toBe('low');
  });

  it('priority esitse en kucuk readyAt secilir', () => {
    const q = new ReadyQueue();
    q.push(item('R1', 'later', 3, 500));
    q.push(item('R1', 'earlier', 3, 100));
    expect(q.pop(1000)?.stepId).toBe('earlier');
  });

  it('priority ve readyAt esitse once giren oge secilir', () => {
    const q = new ReadyQueue();
    q.push(item('R1', 'first', 3, 100));
    q.push(item('R2', 'second', 3, 100));
    expect(q.pop(1000)?.stepId).toBe('first');
    expect(q.pop(1000)?.stepId).toBe('second');
  });

  it('ayni runId ve stepId ile push eskiyi degistirir, size 1 kalir ve yeni priority kullanilir', () => {
    const q = new ReadyQueue();
    q.push(item('R1', 'a', 1, 0));
    q.push(item('R1', 'a', 7, 0));
    expect(q.size()).toBe(1);
    expect(q.pop(0)?.priority).toBe(7);
  });

  it('degistirilen oge en son girmis sayilir ve esit oncelikte sona kalir', () => {
    const q = new ReadyQueue();
    q.push(item('R1', 'a', 3, 0));
    q.push(item('R1', 'b', 3, 0));
    q.push(item('R1', 'a', 3, 0));
    expect(q.pop(0)?.stepId).toBe('b');
    expect(q.pop(0)?.stepId).toBe('a');
  });

  it('remove o kosunun tum ogelerini siler ve silinen sayisini doner', () => {
    const q = new ReadyQueue();
    q.push(item('R1', 'a', 1, 0));
    q.push(item('R1', 'b', 1, 0));
    q.push(item('R2', 'c', 1, 0));
    expect(q.remove('R1')).toBe(2);
    expect(q.size()).toBe(1);
    expect(q.pop(0)?.runId).toBe('R2');
  });

  it('remove olmayan kosu icin 0 doner', () => {
    const q = new ReadyQueue();
    q.push(item('R1', 'a', 1, 0));
    expect(q.remove('R9')).toBe(0);
    expect(q.size()).toBe(1);
  });

  it('nextAt en kucuk readyAt degerini doner', () => {
    const q = new ReadyQueue();
    q.push(item('R1', 'a', 1, 700));
    q.push(item('R1', 'b', 1, 300));
    q.push(item('R1', 'c', 1, 500));
    expect(q.nextAt()).toBe(300);
  });
});

describe('History', () => {
  const ev = (runId: string, type: string, stepId: string | null = null, attempt: number | null = null, reason: string | null = null) =>
    ({ at: 0, runId, type, stepId, attempt, reason });

  it('append seq degerini 1 ile baslatir ve her eklemede birer artirir', () => {
    const h = new History();
    expect(h.append(ev('R1', 'run_started')).seq).toBe(1);
    expect(h.append(ev('R1', 'step_ready', 'a')).seq).toBe(2);
  });

  it('events() tum olaylari eklenme sirasiyla, events(runId) yalniz o kosunun olaylarini doner', () => {
    const h = new History();
    h.append(ev('R1', 'run_started'));
    h.append(ev('R2', 'run_started'));
    h.append(ev('R1', 'step_ready', 'a'));
    expect(h.events().map(e => e.seq)).toEqual([1, 2, 3]);
    expect(h.events('R1').map(e => e.type)).toEqual(['run_started', 'step_ready']);
  });

  it('events() kopya doner; donen diziyi ve elemanlarini degistirmek gecmisi degistirmez', () => {
    const h = new History();
    h.append(ev('R1', 'run_started'));
    const copy = h.events();
    copy[0].type = 'changed';
    copy.length = 0;
    expect(h.events().map(e => e.type)).toEqual(['run_started']);
  });

  it('replay adim denemesini step_started sayisiyla ve son durumu seq sirasina gore hesaplar', () => {
    const h = new History();
    [
      ev('R1', 'run_started'),
      ev('R1', 'step_started', 'a', 1),
      ev('R1', 'step_retry', 'a', 1, 'boom'),
      ev('R1', 'step_started', 'a', 2),
      ev('R1', 'step_done', 'a', 2),
      ev('R1', 'run_done'),
    ].forEach(e => h.append(e));
    const run = replay(h.events()).get('R1');
    expect(run?.state).toBe('done');
    expect(run?.steps.get('a')).toEqual({ state: 'done', attempts: 2 });
  });

  it('replay olay dizisinin sirasindan bagimsizdir, seq sirasi gecerlidir', () => {
    const h = new History();
    [
      ev('R1', 'run_started'),
      ev('R1', 'step_started', 'a', 1),
      ev('R1', 'step_started', 'a', 2),
      ev('R1', 'step_done', 'a', 2),
      ev('R1', 'run_done'),
    ].forEach(e => h.append(e));
    const reversed = [...h.events()].reverse();
    const run = replay(reversed).get('R1');
    expect(run?.state).toBe('done');
    expect(run?.steps.get('a')).toEqual({ state: 'done', attempts: 2 });
  });

  it('replay hic olayi olmayan adimi sonuca koymaz', () => {
    const h = new History();
    h.append(ev('R1', 'run_started'));
    h.append(ev('R1', 'step_started', 'a', 1));
    const run = replay(h.events()).get('R1');
    expect(run?.steps.has('a')).toBe(true);
    expect(run?.steps.has('b')).toBe(false);
  });

  it('step_retry olayindan sonra adim ready durumunda kalir ve attempts degismez', () => {
    const h = new History();
    h.append(ev('R1', 'run_started'));
    h.append(ev('R1', 'step_started', 'a', 1));
    h.append(ev('R1', 'step_retry', 'a', 1, 'boom'));
    const step = replay(h.events()).get('R1')?.steps.get('a');
    expect(step).toEqual({ state: 'ready', attempts: 1 });
  });

  it('step_failed ve run_failed olaylarinda adim ve kosu failed olur', () => {
    const h = new History();
    h.append(ev('R1', 'run_started'));
    h.append(ev('R1', 'step_started', 'a', 1));
    h.append(ev('R1', 'step_failed', 'a', 1, 'x'));
    h.append(ev('R1', 'run_failed'));
    const run = replay(h.events()).get('R1');
    expect(run?.state).toBe('failed');
    expect(run?.steps.get('a')?.state).toBe('failed');
  });

  it('run_cancelled ve step_cancelled olaylarinda kosu ve adim cancelled olur', () => {
    const h = new History();
    h.append(ev('R1', 'run_started'));
    h.append(ev('R1', 'step_started', 'a', 1));
    h.append(ev('R1', 'step_cancelled', 'a'));
    h.append(ev('R1', 'run_cancelled'));
    const run = replay(h.events()).get('R1');
    expect(run?.state).toBe('cancelled');
    expect(run?.steps.get('a')?.state).toBe('cancelled');
  });
});

describe('parseDefinition ve order', () => {
  const problemsOf = (f: () => unknown): { step: string | null; code: string }[] => {
    try {
      f();
    } catch (e) {
      if (e instanceof DefinitionError) return e.problems;
      throw e;
    }
    throw new Error('hata bekleniyordu');
  };
  const one = (extra: Record<string, unknown>) => ({ id: 'flow', steps: [{ id: 'a', ...extra }] });

  it('eksik adim alanlari varsayilanlarla dolar: needs [], when null, priority 0, timeoutMs null, retry {1, 0, 1, 0}', () => {
    const d = parseDefinition({ id: 'flow', steps: [{ id: 'a' }] });
    expect(d.id).toBe('flow');
    expect(d.steps[0]).toEqual({ id: 'a', needs: [], when: null, priority: 0, timeoutMs: null, retry: { maxAttempts: 1, baseMs: 0, factor: 1, maxMs: 0 } });
  });

  it('retry nesnesinde eksik alanlar kendi varsayilanlarini alir (maxAttempts 3 ve baseMs 100 icin factor 1, maxMs 0)', () => {
    const d = parseDefinition(one({ retry: { maxAttempts: 3, baseMs: 100 } }));
    expect(d.steps[0].retry).toEqual({ maxAttempts: 3, baseMs: 100, factor: 1, maxMs: 0 });
  });

  it('parseDefinition girdi nesnesini degistirmez', () => {
    const input = { id: 'flow', steps: [{ id: 'a' }, { id: 'b', needs: ['a'] }] };
    const before = JSON.stringify(input);
    expect(parseDefinition(input).steps.length).toBe(2);
    expect(JSON.stringify(input)).toBe(before);
  });

  it('gecersiz akis id si bad_id ile ve step null ile raporlanir (Flow)', () => {
    expect(problemsOf(() => parseDefinition({ id: 'Flow', steps: [{ id: 'a' }] }))).toEqual([{ step: null, code: 'bad_id' }]);
  });

  it('gecersiz adim id si bad_id ile o adimin id siyle raporlanir (A)', () => {
    expect(problemsOf(() => parseDefinition({ id: 'flow', steps: [{ id: 'A' }] }))).toEqual([{ step: 'A', code: 'bad_id' }]);
  });

  it('id 31 karakter ([a-z][a-z0-9_]{0,30}) kabul edilir, 32 karakter bad_id olur', () => {
    const id31 = 'a' + 'b'.repeat(30);
    const id32 = 'a' + 'b'.repeat(31);
    expect(parseDefinition({ id: 'flow', steps: [{ id: id31 }] }).steps[0].id).toBe(id31);
    expect(problemsOf(() => parseDefinition({ id: 'flow', steps: [{ id: id32 }] }))).toEqual([{ step: id32, code: 'bad_id' }]);
  });

  it('steps bos ise bad_value (step null) doner; 100 adim kabul edilir, 101 adim bad_value verir', () => {
    expect(problemsOf(() => parseDefinition({ id: 'flow', steps: [] }))).toEqual([{ step: null, code: 'bad_value' }]);
    const many = (n: number) => ({ id: 'flow', steps: Array.from({ length: n }, (_, i) => ({ id: 's' + i })) });
    expect(parseDefinition(many(100)).steps.length).toBe(100);
    expect(problemsOf(() => parseDefinition(many(101)))).toEqual([{ step: null, code: 'bad_value' }]);
  });

  it('priority tam sayi degilse bad_value; negatif tam sayi kabul edilir (1.5 icin bad_value, -3 kabul)', () => {
    expect(problemsOf(() => parseDefinition(one({ priority: 1.5 })))).toEqual([{ step: 'a', code: 'bad_value' }]);
    expect(parseDefinition(one({ priority: -3 })).steps[0].priority).toBe(-3);
  });

  it('timeoutMs 0 bad_value verir; null ve pozitif tam sayi kabul edilir (0 icin bad_value, 1500 kabul)', () => {
    expect(problemsOf(() => parseDefinition(one({ timeoutMs: 0 })))).toEqual([{ step: 'a', code: 'bad_value' }]);
    expect(parseDefinition(one({ timeoutMs: 1500 })).steps[0].timeoutMs).toBe(1500);
    expect(parseDefinition(one({ timeoutMs: null })).steps[0].timeoutMs).toBeNull();
  });

  it('retry.maxAttempts 0 ve 11 bad_value verir; 1 ve 10 kabul edilir', () => {
    expect(problemsOf(() => parseDefinition(one({ retry: { maxAttempts: 0 } })))).toEqual([{ step: 'a', code: 'bad_value' }]);
    expect(problemsOf(() => parseDefinition(one({ retry: { maxAttempts: 11 } })))).toEqual([{ step: 'a', code: 'bad_value' }]);
    expect(parseDefinition(one({ retry: { maxAttempts: 1 } })).steps[0].retry.maxAttempts).toBe(1);
    expect(parseDefinition(one({ retry: { maxAttempts: 10 } })).steps[0].retry.maxAttempts).toBe(10);
  });

  it('retry.baseMs -1 bad_value verir; retry.factor 0.5 bad_value verir; factor 2.5 kabul edilir', () => {
    expect(problemsOf(() => parseDefinition(one({ retry: { baseMs: -1 } })))).toEqual([{ step: 'a', code: 'bad_value' }]);
    expect(problemsOf(() => parseDefinition(one({ retry: { factor: 0.5 } })))).toEqual([{ step: 'a', code: 'bad_value' }]);
    expect(parseDefinition(one({ retry: { factor: 2.5 } })).steps[0].retry.factor).toBe(2.5);
  });

  it('gecersiz tanim DefinitionError firlatir ve Error alt sinifidir', () => {
    let caught: unknown = null;
    try {
      parseDefinition(one({ priority: 1.5 }));
    } catch (e) {
      caught = e;
    }
    expect(caught).toBeInstanceOf(DefinitionError);
    expect(caught).toBeInstanceOf(Error);
  });

  it('ayni id ikinci kez gelirse duplicate_id ile ikinci adim raporlanir (a)', () => {
    expect(problemsOf(() => parseDefinition({ id: 'flow', steps: [{ id: 'a' }, { id: 'a' }] }))).toEqual([{ step: 'a', code: 'duplicate_id' }]);
  });

  it('olmayan bir adim ihtiyaci unknown_need ile ihtiyac duyan adim icin raporlanir (b)', () => {
    expect(problemsOf(() => parseDefinition({ id: 'flow', steps: [{ id: 'a' }, { id: 'b', needs: ['zz'] }] }))).toEqual([{ step: 'b', code: 'unknown_need' }]);
  });

  it('bir adim kendisine ihtiyac duyarsa unknown_need raporlanir ve cycle raporlanmaz', () => {
    expect(problemsOf(() => parseDefinition(one({ needs: ['a'] })))).toEqual([{ step: 'a', code: 'unknown_need' }]);
  });

  it('bagimlilik dongusu cycle ile step null olarak raporlanir', () => {
    const def = { id: 'flow', steps: [{ id: 'a', needs: ['b'] }, { id: 'b', needs: ['a'] }] };
    expect(problemsOf(() => parseDefinition(def))).toEqual([{ step: null, code: 'cycle' }]);
  });

  it('sozdizimi hatali when bad_when ile raporlanir (input.n >)', () => {
    expect(problemsOf(() => parseDefinition(one({ when: 'input.n >' })))).toEqual([{ step: 'a', code: 'bad_when' }]);
  });

  it('when icinde izin verilmeyen ad (other.x) bad_when verir', () => {
    expect(problemsOf(() => parseDefinition(one({ when: 'other.x == 1' })))).toEqual([{ step: 'a', code: 'bad_when' }]);
  });

  it('when icinde bagimli olmayan adimin durumu bad_when verir (steps.a.state, a bagimli degil)', () => {
    const def = { id: 'flow', steps: [{ id: 'a' }, { id: 'c', when: `steps.a.state == 'done'` }] };
    expect(problemsOf(() => parseDefinition(def))).toEqual([{ step: 'c', code: 'bad_when' }]);
  });

  it('when icinde bagimli adimin ciktisi ve input kabul edilir', () => {
    const def = { id: 'flow', steps: [{ id: 'a' }, { id: 'b', needs: ['a'], when: 'steps.a.output == 1 && input.n > 1' }] };
    const d = parseDefinition(def);
    expect(d.steps[1].when).toBe('steps.a.output == 1 && input.n > 1');
  });

  it('sorunlar adim sirasiyla listelenir (once unknown_need sonra duplicate_id)', () => {
    const def = { id: 'flow', steps: [{ id: 'a', needs: ['zz'] }, { id: 'a' }] };
    expect(problemsOf(() => parseDefinition(def))).toEqual([{ step: 'a', code: 'unknown_need' }, { step: 'a', code: 'duplicate_id' }]);
  });

  it('bir adimda ayni kod iki kez olussa da bir kez raporlanir (iki olmayan ihtiyac icin tek unknown_need)', () => {
    expect(problemsOf(() => parseDefinition(one({ needs: ['zz', 'yy'] })))).toEqual([{ step: 'a', code: 'unknown_need' }]);
  });

  it('akis id si bozukken cycle raporlanmaz (bad_id tek sorun olarak doner)', () => {
    const def = { id: 'Bad', steps: [{ id: 'a', needs: ['b'] }, { id: 'b', needs: ['a'] }] };
    expect(problemsOf(() => parseDefinition(def))).toEqual([{ step: null, code: 'bad_id' }]);
  });

  it('order once ihtiyaclar gelir, sonra ayni anda secilebilenlerde priority buyuk olan gelir (c, a, b)', () => {
    const def = parseDefinition({ id: 'flow', steps: [{ id: 'a' }, { id: 'b', needs: ['a'] }, { id: 'c', priority: 5 }] });
    expect(order(def)).toEqual(['c', 'a', 'b']);
  });

  it('order esit priority de tanim sirasini korur (x, y, z)', () => {
    const def = parseDefinition({ id: 'flow', steps: [{ id: 'x' }, { id: 'y' }, { id: 'z' }] });
    expect(order(def)).toEqual(['x', 'y', 'z']);
  });

  it('order ihtiyaci olan adimi daha yuksek priority olsa da ihtiyaclarindan sonra koyar (a, b)', () => {
    const def = parseDefinition({ id: 'flow', steps: [{ id: 'a' }, { id: 'b', needs: ['a'], priority: 9 }] });
    expect(order(def)).toEqual(['a', 'b']);
  });
});

describe('Engine', () => {
  const flow = (steps: unknown[]) => parseDefinition({ id: 'flow', steps });
  const make = (steps: unknown[]) => {
    const history = new History();
    const engine = new Engine([flow(steps)], history);
    return { engine, history };
  };

  it('start returns R000001 for the first run and R000002 for the second', () => {
    const { engine } = make([{ id: 'a' }]);
    expect(engine.start('flow', {}, 0)).toBe('R000001');
    expect(engine.start('flow', {}, 0)).toBe('R000002');
  });

  it('start with an unknown definition id throws RangeError and stores no key', () => {
    const { engine } = make([{ id: 'a' }]);
    expect(() => engine.start('nope', {}, 0, 'k')).toThrow(RangeError);
    expect(engine.start('flow', {}, 0, 'k')).toBe('R000001');
  });

  it('a second start with the same key returns the first run id and creates no new run', () => {
    const { engine, history } = make([{ id: 'a' }]);
    const id1 = engine.start('flow', {}, 0, 'k1');
    const id2 = engine.start('flow', {}, 5, 'k1');
    expect(id2).toBe(id1);
    expect(history.events().filter(e => e.type === 'run_started').length).toBe(1);
  });

  it('claim returns the highest-priority ready step with attempt 1', () => {
    const { engine } = make([{ id: 'a', priority: 1 }, { id: 'b', priority: 5 }]);
    const runId = engine.start('flow', {}, 0);
    expect(engine.claim(0)).toEqual({ runId, stepId: 'b', attempt: 1 });
    expect(engine.claim(0)?.stepId).toBe('a');
    expect(engine.claim(0)).toBeNull();
  });

  it('claim returns null when no step is ready', () => {
    const { engine } = make([{ id: 'a' }]);
    engine.start('flow', {}, 0);
    engine.claim(0);
    expect(engine.claim(0)).toBeNull();
  });

  it('a step waits for its needs and becomes ready after complete', () => {
    const { engine } = make([{ id: 'a' }, { id: 'b', needs: ['a'] }]);
    const runId = engine.start('flow', {}, 0);
    expect(engine.claim(0)?.stepId).toBe('a');
    expect(engine.claim(0)).toBeNull();
    expect(engine.complete(runId, 'a', 1, null, 0)).toBe(true);
    expect(engine.claim(0)?.stepId).toBe('b');
  });

  it('complete with a wrong attempt number returns false and leaves the step running', () => {
    const { engine } = make([{ id: 'a' }]);
    const runId = engine.start('flow', {}, 0);
    engine.claim(0);
    expect(engine.complete(runId, 'a', 2, null, 0)).toBe(false);
    expect(engine.fail(runId, 'a', 2, 'x', 0)).toBe(false);
    expect(engine.run(runId).steps[0].state).toBe('running');
  });

  it('complete or fail for a step id that does not exist returns false', () => {
    const { engine } = make([{ id: 'a' }]);
    const runId = engine.start('flow', {}, 0);
    expect(engine.complete(runId, 'zz', 1, null, 0)).toBe(false);
    expect(engine.fail(runId, 'zz', 1, 'x', 0)).toBe(false);
  });

  it('complete with the running attempt finishes a single-step run and sets the output', () => {
    const { engine } = make([{ id: 'a' }]);
    const runId = engine.start('flow', {}, 0);
    expect(engine.claim(0)).toEqual({ runId, stepId: 'a', attempt: 1 });
    expect(engine.complete(runId, 'a', 1, 'out', 5)).toBe(true);
    const view = engine.run(runId);
    expect(view.state).toBe('done');
    expect(view.steps[0].state).toBe('done');
    expect(view.steps[0].output).toBe('out');
  });

  it('output passed to complete is copied and run() returns a copy', () => {
    const { engine } = make([{ id: 'a' }]);
    const runId = engine.start('flow', {}, 0);
    engine.claim(0);
    const out: Vars = { k: 1 };
    engine.complete(runId, 'a', 1, out, 0);
    out.k = 2;
    const view = engine.run(runId);
    expect(view.steps[0].output).toEqual({ k: 1 });
    (view.steps[0].output as Vars).k = 9;
    expect(engine.run(runId).steps[0].output).toEqual({ k: 1 });
  });

  it('input given to start is copied: later changes do not affect when evaluation', () => {
    const { engine } = make([{ id: 'a' }, { id: 'b', needs: ['a'], when: 'input.n == 1' }]);
    const input: Vars = { n: 1 };
    const runId = engine.start('flow', input, 0);
    input.n = 5;
    engine.claim(0);
    engine.complete(runId, 'a', 1, null, 0);
    expect(engine.claim(0)?.stepId).toBe('b');
  });

  it('when sees input and the output of a done dependency', () => {
    const { engine } = make([{ id: 'a' }, { id: 'b', needs: ['a'], when: 'steps.a.output == 5 && input.n == 1' }]);
    const runId = engine.start('flow', { n: 1 }, 0);
    engine.claim(0);
    engine.complete(runId, 'a', 1, 5, 0);
    expect(engine.claim(0)?.stepId).toBe('b');
  });

  it('a step whose when is false is skipped and the run stays running while another step is ready', () => {
    const { engine } = make([{ id: 'a', when: 'input.go == true' }, { id: 'b' }]);
    const runId = engine.start('flow', { go: false }, 0);
    const view = engine.run(runId);
    expect(view.steps.map(s => s.state)).toEqual(['skipped', 'ready']);
    expect(view.state).toBe('running');
  });

  it('a step whose dependencies are all skipped is skipped without evaluating its when', () => {
    const { engine } = make([{ id: 'a', when: 'input.go == true' }, { id: 'b', needs: ['a'], when: 'input.x > 1' }]);
    const runId = engine.start('flow', { go: false, x: 'a' }, 0);
    const view = engine.run(runId);
    expect(view.steps.map(s => s.state)).toEqual(['skipped', 'skipped']);
    expect(view.state).toBe('done');
  });

  it('a when that throws fails the step at once with reason when and fails the run', () => {
    const { engine, history } = make([{ id: 'a', when: 'input.x > 1', retry: { maxAttempts: 3 } }]);
    const runId = engine.start('flow', { x: 'a' }, 0);
    const view = engine.run(runId);
    expect(view.steps[0].state).toBe('failed');
    expect(view.state).toBe('failed');
    expect(view.steps[0].attempts).toBe(0);
    const f = history.events(runId).find(e => e.type === 'step_failed');
    expect(f?.reason).toBe('when');
    expect(f?.attempt).toBe(0);
  });

  it('a when that yields a non-boolean fails the step with reason when', () => {
    const { engine, history } = make([{ id: 'a', when: 'input.n' }]);
    const runId = engine.start('flow', { n: 1 }, 0);
    expect(engine.run(runId).steps[0].state).toBe('failed');
    expect(history.events(runId).find(e => e.type === 'step_failed')?.reason).toBe('when');
  });

  it('a failing step with a delay becomes ready again and is not claimable before the delay', () => {
    const { engine } = make([{ id: 'a', retry: { maxAttempts: 3, baseMs: 100, factor: 2 } }]);
    const runId = engine.start('flow', {}, 0);
    expect(engine.claim(0)?.attempt).toBe(1);
    expect(engine.fail(runId, 'a', 1, 'boom', 10)).toBe(true);
    expect(engine.run(runId).steps[0].state).toBe('ready');
    expect(engine.claim(109)).toBeNull();
    expect(engine.claim(110)).toEqual({ runId, stepId: 'a', attempt: 2 });
  });

  it('step_retry event carries the attempt and reason', () => {
    const { engine, history } = make([{ id: 'a', retry: { maxAttempts: 3, baseMs: 100, factor: 2 } }]);
    const runId = engine.start('flow', {}, 0);
    engine.claim(0);
    engine.fail(runId, 'a', 1, 'boom', 10);
    const retry = history.events(runId).find(e => e.type === 'step_retry');
    expect(retry?.attempt).toBe(1);
    expect(retry?.reason).toBe('boom');
  });

  it('when delayMs returns null the step fails and the run fails after maxAttempts attempts', () => {
    const { engine } = make([{ id: 'a', retry: { maxAttempts: 2 } }]);
    const runId = engine.start('flow', {}, 0);
    engine.claim(0);
    engine.fail(runId, 'a', 1, 'x', 0);
    expect(engine.claim(0)?.attempt).toBe(2);
    expect(engine.fail(runId, 'a', 2, 'y', 0)).toBe(true);
    const view = engine.run(runId);
    expect(view.steps[0].state).toBe('failed');
    expect(view.state).toBe('failed');
    expect(view.steps[0].attempts).toBe(2);
  });

  it('failing a step with no retry fails the run and cancels its unfinished steps', () => {
    const { engine } = make([{ id: 'a', priority: 5 }, { id: 'b', priority: 1 }, { id: 'c', needs: ['a'] }]);
    const runId = engine.start('flow', {}, 0);
    expect(engine.claim(0)?.stepId).toBe('a');
    expect(engine.fail(runId, 'a', 1, 'boom', 0)).toBe(true);
    const view = engine.run(runId);
    expect(view.state).toBe('failed');
    expect(view.steps.map(s => s.state)).toEqual(['failed', 'cancelled', 'cancelled']);
    expect(engine.claim(0)).toBeNull();
  });

  it('cancel returns true for a running run and a second cancel returns false', () => {
    const { engine } = make([{ id: 'a' }]);
    const runId = engine.start('flow', {}, 0);
    expect(engine.cancel(runId, 0)).toBe(true);
    expect(engine.run(runId).state).toBe('cancelled');
    expect(engine.run(runId).steps[0].state).toBe('cancelled');
    expect(engine.cancel(runId, 0)).toBe(false);
  });

  it('cancel returns false for a run that is already done', () => {
    const { engine } = make([{ id: 'a' }]);
    const runId = engine.start('flow', {}, 0);
    engine.claim(0);
    engine.complete(runId, 'a', 1, null, 0);
    expect(engine.cancel(runId, 1)).toBe(false);
  });

  it('tick fails a running step at timeoutMs with reason timeout and returns the count', () => {
    const { engine, history } = make([{ id: 'a', timeoutMs: 100 }]);
    const runId = engine.start('flow', {}, 0);
    engine.claim(0);
    expect(engine.tick(99)).toBe(0);
    expect(engine.tick(100)).toBe(1);
    expect(engine.run(runId).steps[0].state).toBe('failed');
    expect(history.events(runId).find(e => e.type === 'step_failed')?.reason).toBe('timeout');
  });

  it('claim applies tick: a timed out step fails before the claim and claim returns null', () => {
    const { engine } = make([{ id: 'a', timeoutMs: 50 }]);
    const runId = engine.start('flow', {}, 0);
    engine.claim(0);
    expect(engine.claim(60)).toBeNull();
    expect(engine.run(runId).state).toBe('failed');
  });

  it('complete after a timeout returns false', () => {
    const { engine } = make([{ id: 'a', timeoutMs: 50 }]);
    const runId = engine.start('flow', {}, 0);
    engine.claim(0);
    expect(engine.complete(runId, 'a', 1, null, 60)).toBe(false);
  });

  it('start with a now smaller than an earlier now throws RangeError and changes nothing', () => {
    const { engine } = make([{ id: 'a' }]);
    engine.start('flow', {}, 100);
    expect(() => engine.start('flow', {}, 50)).toThrow(RangeError);
    expect(engine.start('flow', {}, 100)).toBe('R000002');
  });

  it('claim and tick with a now smaller than an earlier now throw RangeError', () => {
    const { engine } = make([{ id: 'a' }]);
    engine.start('flow', {}, 0);
    engine.claim(10);
    expect(() => engine.claim(5)).toThrow(RangeError);
    expect(() => engine.tick(5)).toThrow(RangeError);
  });

  it('run and complete throw RangeError for an unknown run id', () => {
    const { engine } = make([{ id: 'a' }]);
    expect(() => engine.run('R999999')).toThrow(RangeError);
    expect(() => engine.complete('R999999', 'a', 1, null, 0)).toThrow(RangeError);
  });

  it('run() lists steps in definition order with state, attempts and null output for steps without output', () => {
    const { engine } = make([{ id: 'a', priority: 0 }, { id: 'b', priority: 9 }]);
    const runId = engine.start('flow', {}, 0);
    const view = engine.run(runId);
    expect(view.steps.map(s => s.id)).toEqual(['a', 'b']);
    expect(view.steps.map(s => s.state)).toEqual(['ready', 'ready']);
    expect(view.steps.map(s => s.attempts)).toEqual([0, 0]);
    expect(view.steps[0].output).toBeNull();
  });

  it('history records run_started, step_ready, step_started, step_done and run_done, and run_done is the last event', () => {
    const { engine, history } = make([{ id: 'a' }]);
    const runId = engine.start('flow', {}, 0);
    engine.claim(0);
    engine.complete(runId, 'a', 1, null, 3);
    const types = history.events(runId).map(e => e.type);
    for (const t of ['run_started', 'step_ready', 'step_started', 'step_done', 'run_done']) {
      expect(types).toContain(t);
    }
    expect(types[types.length - 1]).toBe('run_done');
  });

  it('step_started and step_done carry the attempt and a null reason', () => {
    const { engine, history } = make([{ id: 'a' }]);
    const runId = engine.start('flow', {}, 0);
    engine.claim(0);
    engine.complete(runId, 'a', 1, null, 3);
    const started = history.events(runId).find(e => e.type === 'step_started');
    const done = history.events(runId).find(e => e.type === 'step_done');
    expect(started?.attempt).toBe(1);
    expect(started?.reason).toBeNull();
    expect(done?.attempt).toBe(1);
    expect(done?.reason).toBeNull();
  });
});

describe('criticalPath', () => {
  it('returns the chain of done steps linked by needs with the largest total duration', () => {
    const def = parseDefinition({ id: 'flow', steps: [{ id: 'a' }, { id: 'b', needs: ['a'] }, { id: 'c', needs: ['a'] }] });
    const evs = [
      se(1, 0, 'R1', 'step_started', 'a', 1),
      se(2, 10, 'R1', 'step_done', 'a', 1),
      se(3, 10, 'R1', 'step_started', 'b', 1),
      se(4, 40, 'R1', 'step_done', 'b', 1),
      se(5, 10, 'R1', 'step_started', 'c', 1),
      se(6, 25, 'R1', 'step_done', 'c', 1),
    ];
    expect(criticalPath(def, evs, 'R1')).toEqual(['a', 'b']);
  });

  it('on equal total duration returns the chain whose step sequence comes first by definition index', () => {
    const def = parseDefinition({ id: 'flow', steps: [{ id: 'a' }, { id: 'b', needs: ['a'] }, { id: 'c', needs: ['a'] }] });
    const evs = [
      se(1, 0, 'R1', 'step_started', 'a', 1),
      se(2, 5, 'R1', 'step_done', 'a', 1),
      se(3, 5, 'R1', 'step_started', 'b', 1),
      se(4, 25, 'R1', 'step_done', 'b', 1),
      se(5, 5, 'R1', 'step_started', 'c', 1),
      se(6, 25, 'R1', 'step_done', 'c', 1),
    ];
    expect(criticalPath(def, evs, 'R1')).toEqual(['a', 'b']);
  });

  it('chains only follow needs links: an unlinked longer step alone can be the result', () => {
    const def = parseDefinition({ id: 'flow', steps: [{ id: 'a' }, { id: 'b' }, { id: 'c', needs: ['a'] }] });
    const evs = [
      se(1, 0, 'R1', 'step_started', 'a', 1),
      se(2, 10, 'R1', 'step_done', 'a', 1),
      se(3, 0, 'R1', 'step_started', 'b', 1),
      se(4, 30, 'R1', 'step_done', 'b', 1),
      se(5, 10, 'R1', 'step_started', 'c', 1),
      se(6, 15, 'R1', 'step_done', 'c', 1),
    ];
    expect(criticalPath(def, evs, 'R1')).toEqual(['b']);
  });

  it('returns an empty list when no step is done', () => {
    const def = parseDefinition({ id: 'flow', steps: [{ id: 'a' }] });
    const evs = [se(1, 0, 'R1', 'step_started', 'a', 1)];
    expect(criticalPath(def, evs, 'R1')).toEqual([]);
  });
});
