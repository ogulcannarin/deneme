import { describe, it, expect } from 'vitest';
import type { Priority, TodoItem } from './todo_item';
import { TodoBoard } from './todo_board';

describe('Priority ve TodoItem tipleri', () => {
  it('add her üç önceliği (low, medium, high) olduğu gibi saklar ve döndürür', () => {
    const board = new TodoBoard();
    const levels: Priority[] = ['low', 'medium', 'high'];
    const priorities = levels.map((p) => board.add('görev', p).priority);
    expect(priorities).toEqual(['low', 'medium', 'high']);
  });

  it('add döndürdüğü öğe id, title, priority ve done alanlarını taşır; yeni öğenin done değeri false olur', () => {
    const board = new TodoBoard();
    const item: TodoItem = board.add('Süt al', 'medium');
    expect(item).toEqual({ id: 1, title: 'Süt al', priority: 'medium', done: false });
  });
});

describe('TodoBoard.add', () => {
  it('id 1 ile başlar ve her eklenen öğede bir artar', () => {
    const board = new TodoBoard();
    const ids = [
      board.add('a', 'low').id,
      board.add('b', 'low').id,
      board.add('c', 'high').id,
    ];
    expect(ids).toEqual([1, 2, 3]);
  });

  it('başlık boşluklar kırpıldığında boşsa RangeError fırlatır (boş metin)', () => {
    const board = new TodoBoard();
    expect(() => board.add('', 'low')).toThrow(RangeError);
  });

  it('başlık yalnızca boşluklardan oluşuyorsa RangeError fırlatır', () => {
    const board = new TodoBoard();
    expect(() => board.add('   \t  ', 'high')).toThrow(RangeError);
  });

  it('boşluk içeren ama kırpınca boş kalmayan başlık kabul edilir ve öğe döner', () => {
    const board = new TodoBoard();
    const item = board.add('  x  ', 'low');
    expect(item.id).toBe(1);
  });
});

describe('TodoBoard.complete', () => {
  it('verilen id’li öğeyi tamamlanmış olarak işaretler (bekleyenler listesinden çıkar)', () => {
    const board = new TodoBoard();
    const first = board.add('a', 'low');
    board.add('b', 'low');
    board.complete(first.id);
    expect(board.pending().map((i) => i.id)).toEqual([2]);
  });

  it('var olmayan bir id için RangeError fırlatır', () => {
    const board = new TodoBoard();
    board.add('a', 'low');
    expect(() => board.complete(5)).toThrow(RangeError);
  });

  it('zaten tamamlanmış bir öğeyi tekrar complete etmek hata fırlatmaz ve durumu değiştirmez', () => {
    const board = new TodoBoard();
    const item = board.add('a', 'low');
    board.complete(item.id);
    expect(() => board.complete(item.id)).not.toThrow();
    expect(board.stats()).toEqual({ total: 1, done: 1 });
  });
});

describe('TodoBoard.pending', () => {
  it('tamamlanmamış öğeleri önceliğe göre sıralar: high, sonra medium, sonra low', () => {
    const board = new TodoBoard();
    board.add('d1', 'low');
    board.add('d2', 'high');
    board.add('d3', 'medium');
    expect(board.pending().map((i) => i.title)).toEqual(['d2', 'd3', 'd1']);
  });

  it('aynı öncelikteki öğeler eklenme sırasını korur', () => {
    const board = new TodoBoard();
    board.add('m1', 'medium');
    board.add('h1', 'high');
    board.add('m2', 'medium');
    board.add('h2', 'high');
    expect(board.pending().map((i) => i.title)).toEqual(['h1', 'h2', 'm1', 'm2']);
  });

  it('tamamlanmış öğeleri listeye dahil etmez', () => {
    const board = new TodoBoard();
    const a = board.add('a', 'high');
    board.add('b', 'low');
    board.complete(a.id);
    expect(board.pending().map((i) => i.title)).toEqual(['b']);
  });
});

describe('TodoBoard.stats', () => {
  it('total tamamlananlar dahil tahtadaki tüm öğe sayısını, done ise tamamlanan öğe sayısını verir', () => {
    const board = new TodoBoard();
    const a = board.add('a', 'low');
    board.add('b', 'medium');
    board.add('c', 'high');
    board.complete(a.id);
    expect(board.stats()).toEqual({ total: 3, done: 1 });
  });

  it('boş bir tahtada total ve done ikisi de 0 döner', () => {
    const board = new TodoBoard();
    expect(board.stats()).toEqual({ total: 0, done: 0 });
  });
});
