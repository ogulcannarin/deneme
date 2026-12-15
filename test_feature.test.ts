import { describe, it, expect } from 'vitest';
import { TodoBoard } from './todo_board';
import type { TodoItem } from './todo_item';

describe('TodoBoard', () => {
  it('ilk eklenen öğe 1 kimliğini, sonraki öğe 2 kimliğini alır', () => {
    const board = new TodoBoard();
    const first = board.add('alışveriş', 'low');
    const second = board.add('rapor', 'high');
    expect(first.id).toBe(1);
    expect(second.id).toBe(2);
  });

  it('add verilen başlık, öncelik ve done = false ile bir TodoItem döndürür', () => {
    const board = new TodoBoard();
    const item = board.add('ödev', 'medium');
    expect(item).toEqual({ id: 1, title: 'ödev', priority: 'medium', done: false });
  });

  it('add boş başlıkta RangeError fırlatır', () => {
    const board = new TodoBoard();
    expect(() => board.add('', 'low')).toThrow(RangeError);
  });

  it('add sadece boşluklardan oluşan başlıkta RangeError fırlatır', () => {
    const board = new TodoBoard();
    expect(() => board.add('   \t ', 'low')).toThrow(RangeError);
  });

  it('add boşluklar atıldıktan sonra dolu kalan başlığı kabul eder', () => {
    const board = new TodoBoard();
    const item = board.add('  x  ', 'low');
    expect(item.id).toBe(1);
    expect(board.stats().total).toBe(1);
  });

  it('complete verilen kimlikli öğeyi tamamlanmış yapar', () => {
    const board = new TodoBoard();
    board.add('a', 'low');
    board.add('b', 'low');
    board.complete(2);
    const pendingIds = board.pending().map((i: TodoItem) => i.id);
    expect(pendingIds).toEqual([1]);
    expect(board.stats().done).toBe(1);
  });

  it('complete olmayan bir kimlik için RangeError fırlatır', () => {
    const board = new TodoBoard();
    board.add('a', 'low');
    expect(() => board.complete(99)).toThrow(RangeError);
  });

  it('complete zaten tamamlanmış bir öğe için hata vermez ve durumu değiştirmez', () => {
    const board = new TodoBoard();
    board.add('a', 'low');
    board.complete(1);
    expect(() => board.complete(1)).not.toThrow();
    expect(board.stats()).toEqual({ total: 1, done: 1 });
    expect(board.pending()).toEqual([]);
  });

  it('pending yalnızca tamamlanmamış öğeleri döndürür', () => {
    const board = new TodoBoard();
    board.add('a', 'high');
    board.add('b', 'high');
    board.add('c', 'low');
    board.complete(2);
    const ids = board.pending().map((i: TodoItem) => i.id);
    expect(ids).toEqual([1, 3]);
  });

  it('pending tüm öğeler tamamlanmışsa boş dizi döndürür', () => {
    const board = new TodoBoard();
    board.add('a', 'low');
    board.complete(1);
    expect(board.pending()).toEqual([]);
  });

  it('pending öncelik sırasını high, medium, low olarak verir', () => {
    const board = new TodoBoard();
    board.add('düşük', 'low');
    board.add('orta', 'medium');
    board.add('yüksek', 'high');
    const priorities = board.pending().map((i: TodoItem) => i.priority);
    expect(priorities).toEqual(['high', 'medium', 'low']);
  });

  it('pending aynı öncelikteki öğeleri eklenme sırasıyla verir', () => {
    const board = new TodoBoard();
    board.add('birinci', 'medium');
    board.add('ikinci', 'medium');
    board.add('üçüncü', 'medium');
    const ids = board.pending().map((i: TodoItem) => i.id);
    expect(ids).toEqual([1, 2, 3]);
  });

  it('stats total ve done değerlerini doğru döndürür', () => {
    const board = new TodoBoard();
    board.add('a', 'low');
    board.add('b', 'medium');
    board.add('c', 'high');
    board.complete(1);
    board.complete(3);
    expect(board.stats()).toEqual({ total: 3, done: 2 });
  });

  it('stats boş pano için total 0 ve done 0 döndürür', () => {
    const board = new TodoBoard();
    expect(board.stats()).toEqual({ total: 0, done: 0 });
  });
});
