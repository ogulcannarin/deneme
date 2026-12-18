import { describe, it, expect } from 'vitest';
import { MemoryQueue } from './r8_memory_queue';

describe('MemoryQueue', () => {
  it('publish edilen mesaj get ile gövdesiyle teslim edilir', () => {
    const q = new MemoryQueue();
    q.publish('merhaba');
    const m = q.get();
    expect(m?.body).toBe('merhaba');
  });

  it('get ilk giren ilk çıkar sırasıyla teslim eder', () => {
    const q = new MemoryQueue();
    q.publish('a');
    q.publish('b');
    q.publish('c');
    const first = q.get()!;
    const second = q.get()!;
    const third = q.get()!;
    expect([first.body, second.body, third.body]).toEqual(['a', 'b', 'c']);
  });

  it('bekleyen mesaj yokken get undefined döner', () => {
    const q = new MemoryQueue();
    expect(q.get()).toBeUndefined();
  });

  it('tüm mesajlar teslim edilince get undefined döner', () => {
    const q = new MemoryQueue();
    q.publish('a');
    q.get();
    expect(q.get()).toBeUndefined();
  });

  it('teslim edilmiş mesaj onaylanana kadar tekrar get ile verilmez', () => {
    const q = new MemoryQueue();
    q.publish('a');
    const m = q.get()!;
    expect(m.body).toBe('a');
    expect(q.get()).toBeUndefined();
  });

  it('size yalnız bekleyen mesajları sayar', () => {
    const q = new MemoryQueue();
    q.publish('a');
    q.publish('b');
    expect(q.size()).toBe(2);
    q.get();
    expect(q.size()).toBe(1);
    q.get();
    expect(q.size()).toBe(0);
  });

  it('yeni kuyrukta size 0 döner', () => {
    const q = new MemoryQueue();
    expect(q.size()).toBe(0);
  });

  it('ack sonrası mesaj kalıcı olarak kaldırılır: size değişmez ve get undefined döner', () => {
    const q = new MemoryQueue();
    q.publish('a');
    const m = q.get()!;
    q.ack(m.tag);
    expect(q.size()).toBe(0);
    expect(q.get()).toBeUndefined();
  });

  it('ack bilinmeyen bir tag ile Error fırlatır', () => {
    const q = new MemoryQueue();
    expect(() => q.ack(999)).toThrow(Error);
  });

  it('aynı tag ikinci kez ack edilirse Error fırlatır', () => {
    const q = new MemoryQueue();
    q.publish('a');
    const m = q.get()!;
    q.ack(m.tag);
    expect(() => q.ack(m.tag)).toThrow(Error);
  });

  it('ilk teslimde redelivered false döner', () => {
    const q = new MemoryQueue();
    q.publish('a');
    expect(q.get()!.redelivered).toBe(false);
  });

  it('nack(tag, true) mesajı kuyruğun önüne koyar', () => {
    const q = new MemoryQueue();
    q.publish('a');
    q.publish('b');
    const m = q.get()!;
    q.nack(m.tag, true);
    expect(q.get()!.body).toBe('a');
    expect(q.get()!.body).toBe('b');
  });

  it('requeue edilen mesajın sonraki teslimi redelivered true döner', () => {
    const q = new MemoryQueue();
    q.publish('a');
    const m = q.get()!;
    q.nack(m.tag, true);
    const again = q.get()!;
    expect(again.body).toBe('a');
    expect(again.redelivered).toBe(true);
  });

  it('requeue sonrası size bekleyen mesajları sayar', () => {
    const q = new MemoryQueue();
    q.publish('a');
    q.publish('b');
    const m = q.get()!;
    expect(q.size()).toBe(1);
    q.nack(m.tag, true);
    expect(q.size()).toBe(2);
  });

  it('nack(tag, false) mesajı atar ve tekrar teslim edilmez', () => {
    const q = new MemoryQueue();
    q.publish('a');
    q.publish('b');
    const m = q.get()!;
    q.nack(m.tag, false);
    expect(q.size()).toBe(1);
    expect(q.get()!.body).toBe('b');
    expect(q.get()).toBeUndefined();
  });

  it('birden çok requeue da son requeue edilen mesaj en önce gelir', () => {
    const q = new MemoryQueue();
    q.publish('a');
    q.publish('b');
    q.publish('c');
    const m1 = q.get()!;
    const m2 = q.get()!;
    q.nack(m1.tag, true);
    q.nack(m2.tag, true);
    expect(q.get()!.body).toBe('b');
    expect(q.get()!.body).toBe('a');
    expect(q.get()!.body).toBe('c');
  });

  it('tag değerleri her mesaj için farklıdır', () => {
    const q = new MemoryQueue();
    q.publish('a');
    q.publish('b');
    const t1 = q.get()!.tag;
    const t2 = q.get()!.tag;
    expect(t1).not.toBe(t2);
  });

  it('boş gövdeli mesaj boş string olarak teslim edilir', () => {
    const q = new MemoryQueue();
    q.publish('');
    expect(q.get()!.body).toBe('');
  });

  it('get teslim edilen nesnede tag sayı, body string, redelivered boolean alanları sağlar', () => {
    const q = new MemoryQueue();
    q.publish('x');
    const m = q.get()!;
    expect(typeof m.tag).toBe('number');
    expect(typeof m.body).toBe('string');
    expect(typeof m.redelivered).toBe('boolean');
  });

  it('ack bir mesajı kaldırır, diğer teslim edilmiş mesaj etkilenmez', () => {
    const q = new MemoryQueue();
    q.publish('a');
    q.publish('b');
    const t1 = q.get()!;
    const t2 = q.get()!;
    q.ack(t1.tag);
    q.nack(t2.tag, true);
    const back = q.get()!;
    expect(back.body).toBe('b');
    expect(back.redelivered).toBe(true);
    expect(q.size()).toBe(0);
  });
});
