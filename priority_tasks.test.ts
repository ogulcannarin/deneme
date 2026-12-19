import { describe, it, expect, afterEach } from 'vitest';
import { PriorityTasks } from './priority_tasks';
import { AMQP_URL } from './sandbox_services';

const opened: PriorityTasks[] = [];

async function make(queue: string): Promise<PriorityTasks> {
  const p = new PriorityTasks(AMQP_URL, queue);
  opened.push(p);
  await p.init();
  return p;
}

afterEach(async () => {
  await Promise.allSettled(opened.map((p) => p.close()));
  opened.length = 0;
});

async function takeOrFail(p: PriorityTasks) {
  const t = await p.take();
  if (t === null) throw new Error('expected a waiting task');
  return t;
}

async function failTask(p: PriorityTasks): Promise<void> {
  for (let i = 0; i < 2; i++) {
    const t = await takeOrFail(p);
    expect(await t.retry()).toBe('queued');
  }
  const last = await takeOrFail(p);
  expect(await last.retry()).toBe('failed');
}

describe('PriorityTasks', () => {
  it('init sonrasi kuyruk bos hazir: bekleyen is yok ve failed kuyrugu bos', async () => {
    const p = await make('q_init');
    expect(await p.waiting()).toBe(0);
    expect(await p.takeFailed()).toBeNull();
  });

  it('priority 0 ve 9 kabul edilir ve ikisi de bekleyen is sayisini artirir', async () => {
    const p = await make('q_range_ok');
    await p.add('a', 0);
    await p.add('b', 9);
    expect(await p.waiting()).toBe(2);
  });

  it('priority -1, 10 ve 1.5 RangeError firlatir ve is eklenmez', async () => {
    const p = await make('q_range_bad');
    await expect(p.add('a', -1)).rejects.toThrow(RangeError);
    await expect(p.add('b', 10)).rejects.toThrow(RangeError);
    await expect(p.add('c', 1.5)).rejects.toThrow(RangeError);
    expect(await p.waiting()).toBe(0);
  });

  it('add mesaj onaylandiktan sonra doner: ayni kuyruktaki baska ornek hemen gorur', async () => {
    const p1 = await make('q_confirm');
    const p2 = await make('q_confirm');
    await p1.add('x', 3);
    expect(await p2.waiting()).toBe(1);
  });

  it('ornek: a(1), b(5), c(5) eklenince take sirasi b, c, a', async () => {
    const p = await make('q_example');
    await p.add('a', 1);
    await p.add('b', 5);
    await p.add('c', 5);
    expect((await takeOrFail(p)).text).toBe('b');
    expect((await takeOrFail(p)).text).toBe('c');
    expect((await takeOrFail(p)).text).toBe('a');
  });

  it('yuksek oncelik once verilir: 9 olan is 0 olan isten once gelir', async () => {
    const p = await make('q_high_first');
    await p.add('lo', 0);
    await p.add('hi', 9);
    expect((await takeOrFail(p)).text).toBe('hi');
    expect((await takeOrFail(p)).text).toBe('lo');
  });

  it('esit oncelikte once eklenen is once verilir', async () => {
    const p = await make('q_fifo');
    await p.add('x', 3);
    await p.add('y', 3);
    await p.add('z', 3);
    expect((await takeOrFail(p)).text).toBe('x');
    expect((await takeOrFail(p)).text).toBe('y');
    expect((await takeOrFail(p)).text).toBe('z');
  });

  it('bekleyen is yokken take hemen null doner', async () => {
    const p = await make('q_empty_take');
    expect(await p.take()).toBeNull();
  });

  it('ilk take edilen isin attempt degeri 1, text ve priority eklendigi gibidir', async () => {
    const p = await make('q_first_attempt');
    await p.add('metin', 4);
    const t = await takeOrFail(p);
    expect(t.text).toBe('metin');
    expect(t.priority).toBe(4);
    expect(t.attempt).toBe(1);
  });

  it('alinmis is bitirilene kadar baska orneğe verilmez', async () => {
    const p1 = await make('q_hold');
    const p2 = await make('q_hold');
    await p1.add('x', 2);
    await takeOrFail(p1);
    expect(await p2.take()).toBeNull();
    expect(await p2.waiting()).toBe(0);
  });

  it('done isi kalici olarak kaldirir: sonraki take sadece kalan isi verir', async () => {
    const p = await make('q_done');
    await p.add('d', 3);
    await p.add('e', 1);
    const t = await takeOrFail(p);
    expect(t.text).toBe('d');
    await t.done();
    expect((await takeOrFail(p)).text).toBe('e');
    expect(await p.take()).toBeNull();
    expect(await p.takeFailed()).toBeNull();
  });

  it('retry onceligi 1 dusurur, attempt 1 artirir ve queued doner', async () => {
    const p = await make('q_retry_basic');
    await p.add('r', 5);
    const t = await takeOrFail(p);
    expect(await t.retry()).toBe('queued');
    const t2 = await takeOrFail(p);
    expect(t2.text).toBe('r');
    expect(t2.priority).toBe(4);
    expect(t2.attempt).toBe(2);
  });

  it('retry oncelik 0 olan isi 0 onceliginde tutar ve attempt artirir', async () => {
    const p = await make('q_retry_floor');
    await p.add('z0', 0);
    const t = await takeOrFail(p);
    expect(await t.retry()).toBe('queued');
    const t2 = await takeOrFail(p);
    expect(t2.priority).toBe(0);
    expect(t2.attempt).toBe(2);
  });

  it('retry isi ayni onceligin arkasina ekler', async () => {
    const p = await make('q_retry_behind');
    await p.add('a', 5);
    await p.add('b', 4);
    const t = await takeOrFail(p);
    expect(t.text).toBe('a');
    expect(await t.retry()).toBe('queued');
    expect((await takeOrFail(p)).text).toBe('b');
    const again = await takeOrFail(p);
    expect(again.text).toBe('a');
    expect(again.priority).toBe(4);
    expect(again.attempt).toBe(2);
  });

  it('ardisik retry islerinde attempt 2 ve 3 raporlanir', async () => {
    const p = await make('q_attempts');
    await p.add('k', 6);
    const t1 = await takeOrFail(p);
    expect(await t1.retry()).toBe('queued');
    const t2 = await takeOrFail(p);
    expect(t2.attempt).toBe(2);
    expect(await t2.retry()).toBe('queued');
    const t3 = await takeOrFail(p);
    expect(t3.attempt).toBe(3);
    expect(t3.priority).toBe(4);
  });

  it('ucuncu denemede retry failed doner; is kuyrukta kalmaz ve metni failed kuyruguna gider', async () => {
    const p = await make('q_third');
    await p.add('z', 3);
    await failTask(p);
    expect(await p.waiting()).toBe(0);
    expect(await p.take()).toBeNull();
    expect(await p.takeFailed()).toBe('z');
  });

  it('takeFailed en eski metni once verir, kuyruk bosalinca null', async () => {
    const p = await make('q_failed_order');
    await p.add('f1', 5);
    await failTask(p);
    await p.add('f2', 5);
    await failTask(p);
    expect(await p.takeFailed()).toBe('f1');
    expect(await p.takeFailed()).toBe('f2');
    expect(await p.takeFailed()).toBeNull();
  });

  it('takeFailed, failed kuyrugu bosken null doner', async () => {
    const p = await make('q_failed_empty');
    expect(await p.takeFailed()).toBeNull();
  });

  it('done ikinci kez cagrilinca Error firlatilir', async () => {
    const p = await make('q_done_twice');
    await p.add('d', 2);
    const t = await takeOrFail(p);
    await t.done();
    await expect(t.done()).rejects.toThrow(Error);
  });

  it('done, retry sonrasinda cagrilinca Error firlatilir', async () => {
    const p = await make('q_done_after_retry');
    await p.add('q', 2);
    const t = await takeOrFail(p);
    expect(await t.retry()).toBe('queued');
    await expect(t.done()).rejects.toThrow(Error);
  });

  it('retry, done sonrasinda cagrilinca Error firlatilir ve is yeniden eklenmez', async () => {
    const p = await make('q_retry_after_done');
    await p.add('q', 2);
    const t = await takeOrFail(p);
    await t.done();
    await expect(t.retry()).rejects.toThrow(Error);
    expect(await p.waiting()).toBe(0);
  });

  it('retry ikinci kez cagrilinca Error firlatilir ve is yalnizca bir kez eklenir', async () => {
    const p = await make('q_retry_twice');
    await p.add('w', 5);
    const t = await takeOrFail(p);
    expect(await t.retry()).toBe('queued');
    await expect(t.retry()).rejects.toThrow(Error);
    expect(await p.waiting()).toBe(1);
  });

  it('close alinmis bitirilmemis isi kaybettirmez: yeni ornek ayni text, priority ve attempt ile alir', async () => {
    const p1 = await make('q_close_keep');
    await p1.add('k', 7);
    await takeOrFail(p1);
    await p1.close();
    const p2 = await make('q_close_keep');
    const t = await takeOrFail(p2);
    expect(t.text).toBe('k');
    expect(t.priority).toBe(7);
    expect(t.attempt).toBe(1);
  });

  it('retry sonrasi close: yeniden alinan is dusurulmus oncelik ve artmis attempt ile gelir', async () => {
    const p1 = await make('q_close_retry');
    await p1.add('k2', 5);
    const t = await takeOrFail(p1);
    expect(await t.retry()).toBe('queued');
    await takeOrFail(p1);
    await p1.close();
    const p2 = await make('q_close_retry');
    const t2 = await takeOrFail(p2);
    expect(t2.text).toBe('k2');
    expect(t2.priority).toBe(4);
    expect(t2.attempt).toBe(2);
  });

  it('waiting yalnizca alinmamis isleri sayar', async () => {
    const p = await make('q_waiting');
    await p.add('a', 1);
    await p.add('b', 2);
    await p.add('c', 3);
    await takeOrFail(p);
    expect(await p.waiting()).toBe(2);
  });

  it('bos metin ve Unicode metin oldugu gibi geri gelir', async () => {
    const p = await make('q_unicode');
    await p.add('', 5);
    await p.add('çğış 😀 日本語', 5);
    expect((await takeOrFail(p)).text).toBe('');
    expect((await takeOrFail(p)).text).toBe('çğış 😀 日本語');
  });

  it('iki ornek ayni kuyrugu paylasir: biri ekledigi isi digeri alir', async () => {
    const p1 = await make('q_shared');
    const p2 = await make('q_shared');
    await p1.add('paylasilan', 2);
    expect((await takeOrFail(p2)).text).toBe('paylasilan');
  });
});
