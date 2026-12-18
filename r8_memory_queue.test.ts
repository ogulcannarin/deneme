import { describe, it, expect } from 'vitest';
import { MemoryQueue } from './r8_memory_queue';

describe('publish ve get', () => {
  it('publish edilen mesaj get ile gövdesi aynen ve redelivered false olarak teslim edilir', () => {
    const q = new MemoryQueue();
    q.publish('merhaba');
    const m = q.get()!;
    expect(m.body).toBe('merhaba');
    expect(m.redelivered).toBe(false);
    expect(typeof m.tag).toBe('number');
  });

  it('publish geri dönüş değeri undefined\'dır', () => {
    const q = new MemoryQueue();
    expect(q.publish('x')).toBeUndefined();
  });

  it('bekleyen mesaj yoksa get undefined döner', () => {
    const q = new MemoryQueue();
    expect(q.get()).toBeUndefined();
  });

  it('get mesajları ilk giren ilk çıkar sırasıyla teslim eder', () => {
    const q = new MemoryQueue();
    q.publish('a');
    q.publish('b');
    q.publish('c');
    expect(q.get()!.body).toBe('a');
    expect(q.get()!.body).toBe('b');
    expect(q.get()!.body).toBe('c');
    expect(q.get()).toBeUndefined();
  });

  it('farklı mesajların tagleri birbirinden farklıdır', () => {
    const q = new MemoryQueue();
    q.publish('a');
    q.publish('b');
    const t1 = q.get()!.tag;
    const t2 = q.get()!.tag;
    expect(t1).not.toBe(t2);
  });

  it('teslim edilen mesaj onaylanmadan tekrar get ile teslim edilmez', () => {
    const q = new MemoryQueue();
    q.publish('x');
    expect(q.get()!.body).toBe('x');
    expect(q.get()).toBeUndefined();
  });
});

describe('size', () => {
  it('boş kuyrukta size 0 döner', () => {
    const q = new MemoryQueue();
    expect(q.size()).toBe(0);
  });

  it('size yalnız bekleyen mesajları sayar', () => {
    const q = new MemoryQueue();
    q.publish('a');
    q.publish('b');
    expect(q.size()).toBe(2);
    q.get();
    expect(q.size()).toBe(1);
  });

  it('teslim edilip onaylanmamış mesaj size içinde sayılmaz', () => {
    const q = new MemoryQueue();
    q.publish('a');
    q.get();
    expect(q.size()).toBe(0);
  });

  it('ack size değerini değiştirmez', () => {
    const q = new MemoryQueue();
    q.publish('a');
    q.publish('b');
    const m = q.get()!;
    q.ack(m.tag);
    expect(q.size()).toBe(1);
  });
});

describe('ack', () => {
  it('ack edilen mesaj kuyruktan kalıcı olarak kaldırılır', () => {
    const q = new MemoryQueue();
    q.publish('a');
    const m = q.get()!;
    q.ack(m.tag);
    expect(q.size()).toBe(0);
    expect(q.get()).toBeUndefined();
  });

  it('bilinmeyen bir tag ile ack Error fırlatır', () => {
    const q = new MemoryQueue();
    q.publish('a');
    q.get();
    expect(() => q.ack(987654)).toThrow(Error);
  });

  it('zaten onaylanmış bir tag ile ack tekrar Error fırlatır', () => {
    const q = new MemoryQueue();
    q.publish('a');
    const m = q.get()!;
    q.ack(m.tag);
    expect(() => q.ack(m.tag)).toThrow(Error);
  });

  it('nack ile geri konan mesajın tagi, yeniden teslim edilmeden ack edilemez: Error fırlatır', () => {
    const q = new MemoryQueue();
    q.publish('a');
    const m = q.get()!;
    q.nack(m.tag, true);
    expect(() => q.ack(m.tag)).toThrow(Error);
  });

  it('teslim edilmiş iki mesajdan biri ack edilirse diğeri hâlâ onaylanmayı bekler', () => {
    const q = new MemoryQueue();
    q.publish('a');
    q.publish('b');
    const ma = q.get()!;
    const mb = q.get()!;
    q.ack(ma.tag);
    expect(() => q.ack(mb.tag)).not.toThrow();
  });
});

describe('nack', () => {
  it('nack(tag, true) mesajı bekleyenlerin en önüne koyar', () => {
    const q = new MemoryQueue();
    q.publish('a');
    q.publish('b');
    q.publish('c');
    const ma = q.get()!;
    q.nack(ma.tag, true);
    expect(q.get()!.body).toBe('a');
    expect(q.get()!.body).toBe('b');
  });

  it('yeniden teslim edilen mesaj redelivered true ile gelir', () => {
    const q = new MemoryQueue();
    q.publish('a');
    const m = q.get()!;
    q.nack(m.tag, true);
    const m2 = q.get()!;
    expect(m2.body).toBe('a');
    expect(m2.redelivered).toBe(true);
  });

  it('yeniden teslim edilen mesaj ilk teslimdeki tagi korur', () => {
    const q = new MemoryQueue();
    q.publish('a');
    const m = q.get()!;
    q.nack(m.tag, true);
    const m2 = q.get()!;
    expect(m2.tag).toBe(m.tag);
  });

  it('bir mesaj birden çok kez nack(true) edilse de her teslimde redelivered true ve aynı tag kalır', () => {
    const q = new MemoryQueue();
    q.publish('a');
    const m1 = q.get()!;
    q.nack(m1.tag, true);
    const m2 = q.get()!;
    q.nack(m2.tag, true);
    const m3 = q.get()!;
    expect(m2.redelivered).toBe(true);
    expect(m3.redelivered).toBe(true);
    expect(m2.tag).toBe(m1.tag);
    expect(m3.tag).toBe(m1.tag);
  });

  it('nack(tag, true) ile geri konan mesaj size içinde bekleyen olarak sayılır', () => {
    const q = new MemoryQueue();
    q.publish('a');
    const m = q.get()!;
    q.nack(m.tag, true);
    expect(q.size()).toBe(1);
  });

  it('birden çok mesajdan biri nack(true) edilince önüne geçer ve sonraki mesaj sırada kalır', () => {
    const q = new MemoryQueue();
    q.publish('a');
    q.publish('b');
    q.publish('c');
    q.get();
    const mb = q.get()!;
    q.nack(mb.tag, true);
    const r1 = q.get()!;
    expect(r1.body).toBe('b');
    expect(r1.redelivered).toBe(true);
    const r2 = q.get()!;
    expect(r2.body).toBe('c');
    expect(r2.redelivered).toBe(false);
  });

  it('yeniden teslim edilen mesaj ack edilince kalıcı olarak kaldırılır', () => {
    const q = new MemoryQueue();
    q.publish('a');
    const m = q.get()!;
    q.nack(m.tag, true);
    const m2 = q.get()!;
    q.ack(m2.tag);
    expect(q.get()).toBeUndefined();
    expect(q.size()).toBe(0);
  });

  it('nack(tag, false) mesajı atar; sonraki mesajlar sırayla gelir', () => {
    const q = new MemoryQueue();
    q.publish('a');
    q.publish('b');
    const ma = q.get()!;
    q.nack(ma.tag, false);
    expect(q.size()).toBe(1);
    expect(q.get()!.body).toBe('b');
    expect(q.get()).toBeUndefined();
  });

  it('nack(tag, false) ile atılan mesaj tekrar teslim edilmez', () => {
    const q = new MemoryQueue();
    q.publish('a');
    const m = q.get()!;
    q.nack(m.tag, false);
    expect(q.get()).toBeUndefined();
    expect(q.size()).toBe(0);
  });
});
