import { describe, it, expect } from 'vitest';
import { evaluate, names, ExprError } from './wf_expr';
import { delayMs } from './wf_retry';
import { ReadyQueue } from './wf_queue';
import { History } from './wf_history';

const BS = String.fromCharCode(92);
const Q = String.fromCharCode(39);

function errorOf(fn: () => unknown): ExprError {
  try {
    fn();
  } catch (e) {
    if (e instanceof ExprError) return e;
    throw e;
  }
  throw new Error('hata fırlatılmadı');
}

function ev(runId: string, type: string, stepId: string | null = null, attempt: number | null = null, reason: string | null = null) {
  return { at: 0, runId, type, stepId, attempt, reason };
}

describe('wf_expr', () => {
  it('çarpma toplamadan önce gelir: 1 + 2 * 3 değeri 7', () => {
    expect(evaluate('1 + 2 * 3', {})).toBe(7);
  });
  it('parantez önceliği değiştirir: (1 + 2) * 3 değeri 9', () => {
    expect(evaluate('(1 + 2) * 3', {})).toBe(9);
  });
  it('- ve / soldan sağa işlenir: 10 - 4 - 3 değeri 3, 12 / 4 / 3 değeri 1', () => {
    expect(evaluate('10 - 4 - 3', {})).toBe(3);
    expect(evaluate('12 / 4 / 3', {})).toBe(1);
  });
  it('ondalıklı sayı: 1.5 * 2 değeri 3', () => {
    expect(evaluate('1.5 * 2', {})).toBe(3);
  });
  it('iki metin + ile birleştirilir: ab + cd değeri abcd', () => {
    expect(evaluate(`'ab' + 'cd'`, {})).toBe('abcd');
  });
  it('metin kaçışları: tek tırnak ve ters eğik çizgi çözülür', () => {
    expect(evaluate(Q + 'a' + BS + Q + 'b' + Q, {})).toBe('a' + Q + 'b');
    expect(evaluate(Q + 'a' + BS + BS + 'b' + Q, {})).toBe('a' + BS + 'b');
  });
  it('&& önceliği || den yüksektir: false || true && false değeri false, true || false && false değeri true', () => {
    expect(evaluate('false || true && false', {})).toBe(false);
    expect(evaluate('true || false && false', {})).toBe(true);
  });
  it('karşılaştırma toplamadan sonra gelir: 1 + 1 == 2 ve 2 < 10 değeri true, metinler sözlük sırasıyla karşılaştırılır', () => {
    expect(evaluate('1 + 1 == 2', {})).toBe(true);
    expect(evaluate('2 < 10', {})).toBe(true);
    expect(evaluate(`'abc' < 'abd'`, {})).toBe(true);
  });
  it('== ve != tür dönüştürmez: 1 == true false, metin 1 ile sayı 1 eşit değil, null == null true', () => {
    expect(evaluate('1 == true', {})).toBe(false);
    expect(evaluate(`'1' == 1`, {})).toBe(false);
    expect(evaluate('null == null', {})).toBe(true);
  });
  it('karşılaştırmalar zincirlenemez: 1 < 2 < 3 ExprError verir, position 6', () => {
    expect(errorOf(() => evaluate('1 < 2 < 3', {})).position).toBe(6);
  });
  it('tekli - ve !: -3 + 5 değeri 2, 2 * -3 değeri -6, !false değeri true', () => {
    expect(evaluate('-3 + 5', {})).toBe(2);
    expect(evaluate('2 * -3', {})).toBe(-6);
    expect(evaluate('!false', {})).toBe(true);
  });
  it('names tekrarsız ve artan sıralı ad listesi döndürür: input.ok ve steps.build.output', () => {
    expect(names(`steps.build.output == 'x' && input.ok || steps.build.output`)).toEqual(['input.ok', 'steps.build.output']);
  });
  it('names kısa devre edilen kısımdaki adı da döndürür: false && a.b için a.b', () => {
    expect(names('false && a.b')).toEqual(['a.b']);
  });
  it('nesne alanları okunur: input.amount > 10 değeri 12 için true', () => {
    expect(evaluate('input.amount > 10', { input: { amount: 12 } })).toBe(true);
  });
  it('iç içe alan okunur: steps.build.output değeri ok', () => {
    expect(evaluate('steps.build.output', { steps: { build: { output: 'ok' } } })).toBe('ok');
  });
  it('bulunmayan ad null verir', () => {
    expect(evaluate('input.missing', { input: {} })).toBe(null);
    expect(evaluate('nope', {})).toBe(null);
  });
  it('değeri nesne olan ad null verir', () => {
    expect(evaluate('input', { input: { a: 1 } })).toBe(null);
  });
  it('yalnız nesnenin kendi alanları okunur: toString null verir', () => {
    expect(evaluate('toString', {})).toBe(null);
  });
  it('çıkarma ve tekli eksi yalnız sayı alır: a - b ve -true ExprError position -1 verir', () => {
    expect(errorOf(() => evaluate(`'a' - 'b'`, {})).position).toBe(-1);
    expect(errorOf(() => evaluate('-true', {})).position).toBe(-1);
  });
  it('< karşılaştırması iki sayı ya da iki metin ister: 1 < a ExprError position -1 verir', () => {
    expect(errorOf(() => evaluate(`1 < 'a'`, {})).position).toBe(-1);
  });
  it('&& ve || ile ! yalnız boolean alır: 1 && true ve !1 ExprError position -1 verir', () => {
    expect(errorOf(() => evaluate('1 && true', {})).position).toBe(-1);
    expect(errorOf(() => evaluate('!1', {})).position).toBe(-1);
  });
  it('+ yalnız iki sayıyı ya da iki metni birleştirir: a + 1 ExprError position -1 verir', () => {
    expect(errorOf(() => evaluate(`'a' + 1`, {})).position).toBe(-1);
  });
  it('sıfıra bölme ExprError position -1 verir: 1 / 0 ve 1 / (2 - 2)', () => {
    expect(errorOf(() => evaluate('1 / 0', {})).position).toBe(-1);
    expect(errorOf(() => evaluate('1 / (2 - 2)', {})).position).toBe(-1);
  });
  it('sonucu belirleyen && ve || sağ tarafı değerlendirmez: false && (1 / 0 == 1) false, true || 1 + true true', () => {
    expect(evaluate('false && (1 / 0 == 1)', {})).toBe(false);
    expect(evaluate('true || 1 + true', {})).toBe(true);
  });
  it('sonucu belirlemeyen sağ taraf değerlendirilir: true && 1 + true ExprError position -1 verir', () => {
    expect(errorOf(() => evaluate('true && 1 + true', {})).position).toBe(-1);
  });
  it('sözdizimi hatası kısa devreyle gizlenmez: false && (1 +) ExprError position 13 verir', () => {
    const err = errorOf(() => evaluate('false && (1 +)', {}));
    expect(err).toBeInstanceOf(ExprError);
    expect(err.position).toBe(13);
  });
  it('metin erken biterse position metnin uzunluğudur: true || 1 + için 11', () => {
    expect(errorOf(() => evaluate('true || 1 +', {})).position).toBe(11);
  });
  it('beklenmeyen karakterin position değeri 0 tabanlı yeridir: 1 # 2 için 2', () => {
    expect(errorOf(() => evaluate('1 # 2', {})).position).toBe(2);
  });
  it('kapanmayan tırnakta position açılış tırnağının yeridir: abc için 0, 1 + ab için 4', () => {
    expect(errorOf(() => evaluate(Q + 'abc', {})).position).toBe(0);
    expect(errorOf(() => evaluate('1 + ' + Q + 'ab', {})).position).toBe(4);
  });
  it('beklenmeyen sözcüğün position değeri başladığı yerdir: 1 2 için 2', () => {
    expect(errorOf(() => evaluate('1 2', {})).position).toBe(2);
  });
});

describe('wf_retry', () => {
  it('delayMs attempt 1 için baseMs, attempt 3 için baseMs * factor^2 döndürür (100 ve 400)', () => {
    const p = { maxAttempts: 5, baseMs: 100, factor: 2, maxMs: 0 };
    expect(delayMs(p, 1)).toBe(100);
    expect(delayMs(p, 3)).toBe(400);
  });
  it('delayMs aşağı yuvarlar: baseMs 10, factor 1.5 için attempt 2 da 15, attempt 3 te 22', () => {
    const p = { maxAttempts: 5, baseMs: 10, factor: 1.5, maxMs: 0 };
    expect(delayMs(p, 2)).toBe(15);
    expect(delayMs(p, 3)).toBe(22);
  });
  it('delayMs maxMs ile sınırlar: maxMs 300 iken attempt 2 için 200, attempt 3 için 300', () => {
    const p = { maxAttempts: 5, baseMs: 100, factor: 2, maxMs: 300 };
    expect(delayMs(p, 2)).toBe(200);
    expect(delayMs(p, 3)).toBe(300);
  });
  it('delayMs maxMs 0 iken sınır yoktur: attempt 5 için 1600', () => {
    const p = { maxAttempts: 10, baseMs: 100, factor: 2, maxMs: 0 };
    expect(delayMs(p, 5)).toBe(1600);
  });
  it('delayMs attempt maxAttempts ten küçükken sayı, attempt maxAttempts olduğunda null döndürür', () => {
    const p = { maxAttempts: 3, baseMs: 100, factor: 2, maxMs: 0 };
    expect(delayMs(p, 2)).toBe(200);
    expect(delayMs(p, 3)).toBe(null);
  });
  it('delayMs maxAttempts 1 iken ilk başarısızlıktan sonra null döndürür', () => {
    const p = { maxAttempts: 1, baseMs: 100, factor: 2, maxMs: 0 };
    expect(delayMs(p, 1)).toBe(null);
  });
  it('delayMs baseMs 0 iken attempt 1 için 0 döndürür, null değil', () => {
    const p = { maxAttempts: 3, baseMs: 0, factor: 2, maxMs: 0 };
    expect(delayMs(p, 1)).toBe(0);
  });
  it('delayMs attempt 0, -1 ve 1.5 için RangeError fırlatır', () => {
    const p = { maxAttempts: 5, baseMs: 100, factor: 2, maxMs: 0 };
    expect(() => delayMs(p, 0)).toThrow(RangeError);
    expect(() => delayMs(p, -1)).toThrow(RangeError);
    expect(() => delayMs(p, 1.5)).toThrow(RangeError);
  });
});

describe('wf_queue', () => {
  it('pop hazır öğeler arasında en yüksek öncelikli öğeyi döndürür', () => {
    const q = new ReadyQueue();
    q.push({ runId: 'R1', stepId: 'a', priority: 1, readyAt: 0 });
    q.push({ runId: 'R1', stepId: 'b', priority: 5, readyAt: 0 });
    q.push({ runId: 'R2', stepId: 'c', priority: 3, readyAt: 0 });
    expect(q.pop(0)?.stepId).toBe('b');
  });
  it('pop readyAt değeri now den büyük öğeleri atlar, readyAt now a eşit olanı alır', () => {
    const q = new ReadyQueue();
    q.push({ runId: 'R1', stepId: 'a', priority: 9, readyAt: 100 });
    q.push({ runId: 'R1', stepId: 'b', priority: 1, readyAt: 10 });
    expect(q.pop(50)?.stepId).toBe('b');
    expect(q.pop(50)).toBe(null);
    expect(q.pop(100)?.stepId).toBe('a');
    const r = new ReadyQueue();
    r.push({ runId: 'R1', stepId: 'x', priority: 1, readyAt: 50 });
    expect(r.pop(49)).toBe(null);
    expect(r.pop(50)?.stepId).toBe('x');
  });
  it('öncelik eşitliğinde en küçük readyAt olan öğe seçilir', () => {
    const q = new ReadyQueue();
    q.push({ runId: 'R1', stepId: 'a', priority: 1, readyAt: 20 });
    q.push({ runId: 'R1', stepId: 'b', priority: 1, readyAt: 10 });
    expect(q.pop(30)?.stepId).toBe('b');
  });
  it('öncelik ve readyAt eşitse önce giren öğe seçilir', () => {
    const q = new ReadyQueue();
    q.push({ runId: 'R1', stepId: 'a', priority: 1, readyAt: 10 });
    q.push({ runId: 'R1', stepId: 'b', priority: 1, readyAt: 10 });
    expect(q.pop(10)?.stepId).toBe('a');
  });
  it('aynı runId ve stepId ile push eskisinin yerine geçer ve size 1 kalır', () => {
    const q = new ReadyQueue();
    q.push({ runId: 'R1', stepId: 'a', priority: 1, readyAt: 0 });
    q.push({ runId: 'R1', stepId: 'a', priority: 7, readyAt: 0 });
    expect(q.size()).toBe(1);
    expect(q.pop(0)?.priority).toBe(7);
  });
  it('yerine geçen öğe en son girmiş sayılır', () => {
    const q = new ReadyQueue();
    q.push({ runId: 'R1', stepId: 'a', priority: 1, readyAt: 0 });
    q.push({ runId: 'R1', stepId: 'b', priority: 1, readyAt: 0 });
    q.push({ runId: 'R1', stepId: 'a', priority: 1, readyAt: 0 });
    expect(q.pop(0)?.stepId).toBe('b');
    expect(q.pop(0)?.stepId).toBe('a');
  });
  it('pop döndürdüğü öğeyi kuyruktan çıkarır; hazır öğe yoksa null döner', () => {
    const q = new ReadyQueue();
    q.push({ runId: 'R1', stepId: 'a', priority: 1, readyAt: 0 });
    q.push({ runId: 'R1', stepId: 'b', priority: 1, readyAt: 0 });
    expect(q.pop(0)?.stepId).toBe('a');
    expect(q.size()).toBe(1);
    expect(q.pop(0)?.stepId).toBe('b');
    expect(q.pop(0)).toBe(null);
  });
  it('remove bir koşunun bütün öğelerini çıkarır ve sayısını döndürür; bilinmeyen koşu için 0', () => {
    const q = new ReadyQueue();
    q.push({ runId: 'R1', stepId: 'a', priority: 1, readyAt: 0 });
    q.push({ runId: 'R1', stepId: 'b', priority: 1, readyAt: 0 });
    q.push({ runId: 'R2', stepId: 'a', priority: 1, readyAt: 0 });
    expect(q.remove('R1')).toBe(2);
    expect(q.size()).toBe(1);
    expect(q.pop(0)?.runId).toBe('R2');
    expect(q.remove('R9')).toBe(0);
  });
  it('size kuyruktaki öğe sayısını döndürür', () => {
    const q = new ReadyQueue();
    expect(q.size()).toBe(0);
    q.push({ runId: 'R1', stepId: 'a', priority: 1, readyAt: 0 });
    q.push({ runId: 'R1', stepId: 'b', priority: 1, readyAt: 0 });
    expect(q.size()).toBe(2);
  });
  it('nextAt en küçük readyAt değerini döndürür; boş kuyrukta null', () => {
    const q = new ReadyQueue();
    expect(q.nextAt()).toBe(null);
    q.push({ runId: 'R1', stepId: 'a', priority: 1, readyAt: 30 });
    q.push({ runId: 'R1', stepId: 'b', priority: 1, readyAt: 10 });
    q.push({ runId: 'R1', stepId: 'c', priority: 1, readyAt: 20 });
    expect(q.nextAt()).toBe(10);
  });
});

describe('wf_history', () => {
  it('append seq değerini 1 den başlayıp birer artırarak verir ve saklanan olayı döndürür', () => {
    const h = new History();
    const first = h.append(ev('R1', 'run_started'));
    const second = h.append(ev('R1', 'step_ready', 'a'));
    expect(first.seq).toBe(1);
    expect(second.seq).toBe(2);
    expect(h.events().map((e) => e.seq)).toEqual([1, 2]);
  });
  it('events runId verilirse yalnız o koşunun olaylarını seq sırasıyla, verilmezse hepsini döndürür', () => {
    const h = new History();
    h.append(ev('R1', 'run_started'));
    h.append(ev('R2', 'run_started'));
    h.append(ev('R1', 'step_ready', 'a'));
    expect(h.events('R1').map((e) => e.seq)).toEqual([1, 3]);
    expect(h.events().map((e) => e.seq)).toEqual([1, 2, 3]);
  });
  it('events döndürdüğü kopyayı değiştirmek geçmişi değiştirmez', () => {
    const h = new History();
    h.append(ev('R1', 'run_started'));
    const copy = h.events();
    copy[0]!.type = 'changed';
    expect(h.events()[0]?.type).toBe('run_started');
  });
  it('replay koşunun son durumunu olaylardan kurar: run_done done, run_failed failed, run_cancelled cancelled', () => {
    const h = new History();
    h.append(ev('R1', 'run_started'));
    h.append(ev('R1', 'run_done'));
    h.append(ev('R2', 'run_started'));
    h.append(ev('R2', 'run_failed'));
    h.append(ev('R3', 'run_started'));
    h.append(ev('R3', 'run_cancelled'));
    const map = h.replay(h.events());
    expect(map.get('R1')?.state).toBe('done');
    expect(map.get('R2')?.state).toBe('failed');
    expect(map.get('R3')?.state).toBe('cancelled');
  });
  it('replay adım durumunu ve attempts değerini (step_started sayısı) hesaplar', () => {
    const h = new History();
    h.append(ev('R1', 'run_started'));
    h.append(ev('R1', 'step_started', 'a', 1));
    h.append(ev('R1', 'step_retry', 'a', 1, 'x'));
    h.append(ev('R1', 'step_started', 'a', 2));
    h.append(ev('R1', 'step_done', 'a', 2));
    h.append(ev('R1', 'run_done'));
    const run = h.replay(h.events()).get('R1');
    expect(run?.steps.get('a')?.state).toBe('done');
    expect(run?.steps.get('a')?.attempts).toBe(2);
  });
  it('replay hiç olayı olmayan adımı sonuçta yer almaz', () => {
    const h = new History();
    h.append(ev('R1', 'run_started'));
    h.append(ev('R1', 'step_ready', 'b'));
    const run = h.replay(h.events()).get('R1');
    expect(run?.steps.get('a')).toBeUndefined();
    expect(run?.steps.get('b')?.state).toBe('ready');
  });
  it('replay olayların dizi sırasından bağımsızdır, seq belirler', () => {
    const h = new History();
    h.append(ev('R1', 'run_started'));
    h.append(ev('R1', 'step_started', 'a', 1));
    h.append(ev('R1', 'step_retry', 'a', 1, 'x'));
    h.append(ev('R1', 'step_started', 'a', 2));
    h.append(ev('R1', 'step_done', 'a', 2));
    h.append(ev('R1', 'run_done'));
    const reversed = [...h.events()].reverse();
    const run = h.replay(reversed).get('R1');
    expect(run?.state).toBe('done');
    expect(run?.steps.get('a')?.state).toBe('done');
    expect(run?.steps.get('a')?.attempts).toBe(2);
  });
});
