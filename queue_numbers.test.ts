import { describe, it, expect } from 'vitest';
import { QueueNumbers } from './queue_numbers';

describe('sıramatik', () => {
  it('Yeni QueueNumbers örneği hiç bilet alınmamış olarak başlar', () => {
    const q = new QueueNumbers();
    expect(q).toBeInstanceOf(QueueNumbers);
    expect(q.waiting()).toBe(0);
    expect(q.take()).toBe(1);
  });

  it('İlk bilet numarası 1 dir ve her alınan bilette bir artar', () => {
    const q = new QueueNumbers();
    expect(q.take()).toBe(1);
    expect(q.take()).toBe(2);
    expect(q.take()).toBe(3);
  });

  it('take(true) ve take() aynı sıradan numara alır', () => {
    const q = new QueueNumbers();
    expect(q.take(true)).toBe(1);
    expect(q.take()).toBe(2);
    expect(q.take(true)).toBe(3);
    expect(q.take(false)).toBe(4);
  });

  it('take() argümansız çağrıldığında sıradan bilet verir', () => {
    const q = new QueueNumbers();
    expect(q.take()).toBe(1);
    expect(q.take(true)).toBe(2);
    expect(q.call(1)).toBe(2);
    expect(q.call(1)).toBe(1);
  });

  it('take(false) sıradan bilet verir', () => {
    const q = new QueueNumbers();
    expect(q.take(false)).toBe(1);
    expect(q.take(true)).toBe(2);
    expect(q.call(1)).toBe(2);
    expect(q.call(1)).toBe(1);
  });

  it('Kimse beklemiyorken call(desk) null döner', () => {
    const q = new QueueNumbers();
    expect(q.call(1)).toBeNull();
    expect(q.call(2)).toBeNull();
  });

  it('call(desk) sıradaki kişinin bilet numarasını döner', () => {
    const q = new QueueNumbers();
    q.take();
    q.take();
    expect(q.call(1)).toBe(1);
    expect(q.call(1)).toBe(2);
  });

  it('Öncelikli biletler, alındıkları sıradan bağımsız olarak önce çağrılır', () => {
    const q = new QueueNumbers();
    expect(q.take()).toBe(1);
    expect(q.take(true)).toBe(2);
    expect(q.call(1)).toBe(2);
    expect(q.call(1)).toBe(1);
  });

  it('Aynı türdeki biletler alındıkları sırayla (FIFO) çağrılır', () => {
    const q = new QueueNumbers();
    q.take();
    q.take();
    q.take();
    expect(q.call(1)).toBe(1);
    expect(q.call(1)).toBe(2);
    expect(q.call(1)).toBe(3);
  });

  it('Öncelikli biletler de kendi arasında alındıkları sırayla çağrılır', () => {
    const q = new QueueNumbers();
    q.take(true);
    q.take(true);
    q.take(true);
    expect(q.call(1)).toBe(1);
    expect(q.call(1)).toBe(2);
    expect(q.call(1)).toBe(3);
  });

  it('Karışık alımda öncelikli ve sıradan biletler ayrı ayrı FIFO sırayla çağrılır', () => {
    const q = new QueueNumbers();
    expect(q.take(true)).toBe(1);
    expect(q.take()).toBe(2);
    expect(q.take(true)).toBe(3);
    expect(q.take()).toBe(4);
    expect(q.call(1)).toBe(1);
    expect(q.call(1)).toBe(3);
    expect(q.call(1)).toBe(2);
    expect(q.call(1)).toBe(4);
    expect(q.call(1)).toBeNull();
  });

  it('Hiç çağrı yapılmamış gişede serving null döner', () => {
    const q = new QueueNumbers();
    q.take();
    expect(q.serving(1)).toBeNull();
  });

  it('serving(desk) o gişeye en son çağrılan numarayı döner', () => {
    const q = new QueueNumbers();
    q.take();
    q.take(true);
    expect(q.call(1)).toBe(2);
    expect(q.serving(1)).toBe(2);
  });

  it('Her gişenin serving değeri diğer gişelerden bağımsızdır', () => {
    const q = new QueueNumbers();
    q.take();
    q.take();
    expect(q.call(1)).toBe(1);
    expect(q.call(2)).toBe(2);
    expect(q.serving(1)).toBe(1);
    expect(q.serving(2)).toBe(2);
  });

  it('Bir gişeye yeni çağrı yapılınca serving o yeni numarayı gösterir', () => {
    const q = new QueueNumbers();
    q.take();
    q.take();
    q.call(1);
    expect(q.serving(1)).toBe(1);
    q.call(1);
    expect(q.serving(1)).toBe(2);
  });

  it('Boş kuyrukta yapılan call null döner ve serving önceki değerini korur', () => {
    const q = new QueueNumbers();
    q.take();
    expect(q.call(1)).toBe(1);
    expect(q.call(1)).toBeNull();
    expect(q.serving(1)).toBe(1);
  });

  it('Gişeye hiç numara çağrılmadıysa boş call sonrası serving null kalır', () => {
    const q = new QueueNumbers();
    expect(q.call(1)).toBeNull();
    expect(q.serving(1)).toBeNull();
  });

  it('waiting başlangıçta 0 döner', () => {
    const q = new QueueNumbers();
    expect(q.waiting()).toBe(0);
  });

  it('waiting öncelikli ve sıradan bekleyenleri birlikte sayar', () => {
    const q = new QueueNumbers();
    q.take();
    q.take(true);
    q.take();
    expect(q.waiting()).toBe(3);
  });

  it('Her başarılı call waiting değerini bir azaltır', () => {
    const q = new QueueNumbers();
    q.take();
    q.take(true);
    q.take();
    q.call(1);
    expect(q.waiting()).toBe(2);
    q.call(2);
    expect(q.waiting()).toBe(1);
  });

  it('Boş kuyrukta yapılan call waiting değerini değiştirmez', () => {
    const q = new QueueNumbers();
    q.take();
    q.call(1);
    expect(q.waiting()).toBe(0);
    expect(q.call(1)).toBeNull();
    expect(q.waiting()).toBe(0);
  });

  it('Kuyruk boşaldıktan sonra alınan yeni bilet numarası artmaya devam eder', () => {
    const q = new QueueNumbers();
    expect(q.take()).toBe(1);
    expect(q.call(1)).toBe(1);
    expect(q.take()).toBe(2);
    expect(q.call(1)).toBe(2);
  });
});
