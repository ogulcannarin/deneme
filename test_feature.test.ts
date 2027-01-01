import { describe, it, expect } from 'vitest';
import { TodoBoard } from './todo_board';
import type { Priority, TodoItem } from './todo_item';

describe('TodoBoard.add', () => {
  it('ilk eklenen görevin id değeri 1, ikincinin 2 olur', () => {
    const board = new TodoBoard();
    const first = board.add('Süt al', 'low');
    const second = board.add('Ekmek al', 'high');
    expect(first.id).toBe(1);
    expect(second.id).toBe(2);
  });

  it('add dönen değer verilen başlık ve önceliğe sahip, done değeri false olan bir TodoItem döndürür', () => {
    const board = new TodoBoard();
    const item: TodoItem = board.add('Rapor yaz', 'medium');
    expect(item.title).toBe('Rapor yaz');
    expect(item.priority).toBe('medium');
    expect(item.done).toBe(false);
  });

  it('add başlığı verildiği gibi saklar, boşlukları kırpmaz', () => {
    const board = new TodoBoard();
    const item = board.add('  Süt ', 'low');
    expect(item.title).toBe('  Süt ');
  });

  it('add boş başlıkta RangeError fırlatır', () => {
    const board = new TodoBoard();
    expect(() => board.add('', 'low')).toThrow(RangeError);
  });

  it('add yalnızca boşluklardan oluşan başlıkta RangeError fırlatır', () => {
    const board = new TodoBoard();
    expect(() => board.add('   \t  ', 'high')).toThrow(RangeError);
  });

  it('add tek karakterlik boşluk olmayan başlığı kabul eder', () => {
    const board = new TodoBoard();
    const item = board.add('a', 'low');
    expect(item.title).toBe('a');
  });
});

describe('TodoBoard.complete', () => {
  it('complete ile işaretlenen görev pending listesinden çıkar', () => {
    const board = new TodoBoard();
    const item = board.add('Görev', 'low');
    board.complete(item.id);
    expect(board.pending().map((t) => t.id)).not.toContain(item.id);
  });

  it('complete ile işaretlenen görev stats içinde done sayısını artırır', () => {
    const board = new TodoBoard();
    const item = board.add('Görev', 'low');
    board.add('Başka', 'low');
    board.complete(item.id);
    expect(board.stats().done).toBe(1);
  });

  it('complete var olmayan id için RangeError fırlatır', () => {
    const board = new TodoBoard();
    board.add('Görev', 'low');
    expect(() => board.complete(99)).toThrow(RangeError);
  });

  it('complete boş panoda herhangi bir id için RangeError fırlatır', () => {
    const board = new TodoBoard();
    expect(() => board.complete(1)).toThrow(RangeError);
  });

  it('zaten tamamlanmış bir görevi tekrar complete etmek hata fırlatmaz ve durumu değiştirmez', () => {
    const board = new TodoBoard();
    const item = board.add('Görev', 'low');
    board.add('Diğer', 'low');
    board.complete(item.id);
    expect(() => board.complete(item.id)).not.toThrow();
    expect(board.stats()).toEqual({ total: 2, done: 1 });
  });
});

describe('TodoBoard.pending', () => {
  it('pending yalnızca tamamlanmamış görevleri döndürür', () => {
    const board = new TodoBoard();
    const a = board.add('A', 'low');
    const b = board.add('B', 'low');
    board.complete(a.id);
    expect(board.pending().map((t) => t.id)).toEqual([b.id]);
  });

  it('pending öncelik sırasını high, medium, low olarak uygular', () => {
    const board = new TodoBoard();
    board.add('a', 'low');
    board.add('b', 'medium');
    board.add('c', 'high');
    const titles = board.pending().map((t) => t.title);
    expect(titles).toEqual(['c', 'b', 'a']);
  });

  it('pending aynı öncelikteki görevleri eklenme sırasıyla listeler', () => {
    const board = new TodoBoard();
    board.add('a', 'low');
    board.add('b', 'high');
    board.add('c', 'high');
    board.add('d', 'medium');
    board.add('e', 'high');
    const titles = board.pending().map((t) => t.title);
    expect(titles).toEqual(['b', 'c', 'e', 'd', 'a']);
  });

  it('pending boş panoda boş dizi döndürür', () => {
    const board = new TodoBoard();
    expect(board.pending()).toEqual([]);
  });
});

describe('TodoBoard.stats', () => {
  it('stats toplam eklenen görev sayısını ve tamamlananları döndürür', () => {
    const board = new TodoBoard();
    const a = board.add('a', 'low');
    board.add('b', 'medium');
    board.add('c', 'high');
    board.complete(a.id);
    expect(board.stats()).toEqual({ total: 3, done: 1 });
  });

  it('boş panoda stats total ve done değerlerini 0 döndürür', () => {
    const board = new TodoBoard();
    expect(board.stats()).toEqual({ total: 0, done: 0 });
  });
});
