import { describe, it, expect } from 'vitest';
import { RingBuffer } from './ring_buffer';

describe('RingBuffer oluşturma', () => {
  it('capacity 0 ile oluşturulunca RangeError fırlatır', () => {
    expect(() => new RingBuffer<number>(0)).toThrow(RangeError);
  });

  it('capacity -1 ile oluşturulunca RangeError fırlatır', () => {
    expect(() => new RingBuffer<number>(-1)).toThrow(RangeError);
  });

  it('capacity 0.5 ile oluşturulunca (1 den küçük) RangeError fırlatır', () => {
    expect(() => new RingBuffer<number>(0.5)).toThrow(RangeError);
  });

  it('capacity 1 kabul edilir ve yeni tampon size 0 verir', () => {
    const buf = new RingBuffer<number>(1);
    expect(buf.size).toBe(0);
  });
});

describe('RingBuffer size ve toArray', () => {
  it('yeni tampon boşken toArray boş dizi döndürür', () => {
    const buf = new RingBuffer<number>(3);
    expect(buf.toArray()).toEqual([]);
  });

  it('push bir öğe ekler; toArray onu içerir ve size 1 olur', () => {
    const buf = new RingBuffer<string>(3);
    buf.push('a');
    expect(buf.toArray()).toEqual(['a']);
    expect(buf.size).toBe(1);
  });

  it('kapasite dolmadan itilen öğeler eskiden yeniye sırasıyla döner', () => {
    const buf = new RingBuffer<number>(5);
    buf.push(1);
    buf.push(2);
    buf.push(3);
    expect(buf.toArray()).toEqual([1, 2, 3]);
  });

  it('kapasite doluyken push en eski öğeyi atar ve en yeni öğeleri eskiden yeniye döndürür', () => {
    const buf = new RingBuffer<number>(3);
    buf.push(1);
    buf.push(2);
    buf.push(3);
    buf.push(4);
    expect(buf.toArray()).toEqual([2, 3, 4]);
  });

  it('kapasite kadar öğe itildiğinde hepsi tutulur, bir sonraki push en eskiyi atar', () => {
    const buf = new RingBuffer<number>(3);
    buf.push(1);
    buf.push(2);
    buf.push(3);
    expect(buf.toArray()).toEqual([1, 2, 3]);
    expect(buf.size).toBe(3);
    buf.push(4);
    expect(buf.toArray()).toEqual([2, 3, 4]);
  });

  it('çok sayıda push sonrası kapasite 3 olan tamponun size değeri 3 kalır', () => {
    const buf = new RingBuffer<number>(3);
    for (let i = 1; i <= 10; i++) {
      buf.push(i);
    }
    expect(buf.size).toBe(3);
    expect(buf.toArray()).toEqual([8, 9, 10]);
  });

  it('size her push ile artar ve kapasitede durur', () => {
    const buf = new RingBuffer<number>(2);
    buf.push(1);
    expect(buf.size).toBe(1);
    buf.push(2);
    expect(buf.size).toBe(2);
    buf.push(3);
    expect(buf.size).toBe(2);
    buf.push(4);
    expect(buf.size).toBe(2);
  });

  it('capacity 1 ile her push önceki öğeyi atar', () => {
    const buf = new RingBuffer<string>(1);
    buf.push('x');
    buf.push('y');
    expect(buf.toArray()).toEqual(['y']);
    expect(buf.size).toBe(1);
  });

  it('toArray her çağrıda yeni bir dizi döndürür; dönen diziyi değiştirmek tamponu değiştirmez', () => {
    const buf = new RingBuffer<number>(3);
    buf.push(1);
    buf.push(2);
    const first = buf.toArray();
    first.push(99);
    expect(buf.toArray()).toEqual([1, 2]);
    expect(buf.size).toBe(2);
  });
});
