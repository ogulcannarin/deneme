import { describe, it, expect } from 'vitest';
import { Board, BoardError, WipLimitError } from './kanban_board';

function thrown(fn: () => unknown): unknown {
  try {
    fn();
  } catch (e) {
    return e;
  }
  throw new Error('hata fırlatılmadı');
}

function std(): Board {
  return new Board([{ name: 'todo' }, { name: 'doing', wipLimit: 2 }, { name: 'done' }]);
}

describe('kurulum', () => {
  it('en az bir sütun olmadan kurulum BoardError verir', () => {
    expect(thrown(() => new Board([]))).toBeInstanceOf(BoardError);
  });

  it('boş sütun adı BoardError verir', () => {
    expect(thrown(() => new Board([{ name: '' }]))).toBeInstanceOf(BoardError);
  });

  it('yinelenen sütun adı BoardError verir', () => {
    expect(thrown(() => new Board([{ name: 'a' }, { name: 'a' }]))).toBeInstanceOf(BoardError);
  });

  it('wipLimit 0 olduğunda BoardError verir', () => {
    expect(thrown(() => new Board([{ name: 'a', wipLimit: 0 }]))).toBeInstanceOf(BoardError);
  });

  it('wipLimit -1 olduğunda BoardError verir', () => {
    expect(thrown(() => new Board([{ name: 'a', wipLimit: -1 }]))).toBeInstanceOf(BoardError);
  });

  it('wipLimit 1.5 olduğunda BoardError verir', () => {
    expect(thrown(() => new Board([{ name: 'a', wipLimit: 1.5 }]))).toBeInstanceOf(BoardError);
  });

  it('wipLimit 1 kabul edilir ve ikinci kart WipLimitError verir', () => {
    const b = new Board([{ name: 'a', wipLimit: 1 }]);
    b.addCard('x');
    expect(thrown(() => b.addCard('y'))).toBeInstanceOf(WipLimitError);
  });

  it('wipLimit verilmeyen sütun sınırsızdır', () => {
    const b = new Board([{ name: 'a' }]);
    for (let i = 0; i < 5; i++) b.addCard('x');
    expect(b.column('a')).toHaveLength(5);
  });

  it('WipLimitError bir BoardError alt sınıfıdır', () => {
    const b = new Board([{ name: 'a', wipLimit: 1 }]);
    b.addCard('x');
    const e = thrown(() => b.addCard('y'));
    expect(e).toBeInstanceOf(WipLimitError);
    expect(e).toBeInstanceOf(BoardError);
  });
});

describe('addCard', () => {
  it('kartı ilk sütuna ekler ve C1 kimliğini döner', () => {
    const b = std();
    expect(b.addCard('x')).toBe('C1');
    expect(b.column('todo')).toEqual(['C1']);
  });

  it('kimlikleri C1, C2, C3 sırasıyla artan olarak üretir', () => {
    const b = std();
    const ids = [b.addCard('a'), b.addCard('b'), b.addCard('c')];
    expect(ids).toEqual(['C1', 'C2', 'C3']);
  });

  it('boş başlık BoardError verir', () => {
    expect(thrown(() => std().addCard(''))).toBeInstanceOf(BoardError);
  });

  it('başarısız addCard kart numarası tüketmez', () => {
    const b = std();
    thrown(() => b.addCard(''));
    expect(b.addCard('x')).toBe('C1');
  });

  it('ilk sütun sınırındayken addCard WipLimitError verir', () => {
    const b = new Board([{ name: 'todo', wipLimit: 1 }, { name: 'done' }]);
    b.addCard('x');
    expect(thrown(() => b.addCard('y'))).toBeInstanceOf(WipLimitError);
  });

  it('reddedilen addCard ilk sütunu değiştirmez', () => {
    const b = new Board([{ name: 'todo', wipLimit: 1 }, { name: 'done' }]);
    b.addCard('x');
    thrown(() => b.addCard('y'));
    expect(b.column('todo')).toEqual(['C1']);
  });
});

describe('move', () => {
  it('kartı sağdaki bitişik sütuna taşır', () => {
    const b = std();
    b.addCard('x');
    b.move('C1', 'doing');
    expect(b.column('doing')).toEqual(['C1']);
    expect(b.column('todo')).toEqual([]);
  });

  it('kartı soldaki bitişik sütuna taşır', () => {
    const b = std();
    b.addCard('x');
    b.move('C1', 'doing');
    b.move('C1', 'todo');
    expect(b.column('todo')).toEqual(['C1']);
    expect(b.column('doing')).toEqual([]);
  });

  it('bitişik olmayan sütuna taşıma BoardError verir', () => {
    const b = std();
    b.addCard('x');
    expect(thrown(() => b.move('C1', 'done'))).toBeInstanceOf(BoardError);
  });

  it('aynı sütuna taşıma BoardError verir', () => {
    const b = std();
    b.addCard('x');
    expect(thrown(() => b.move('C1', 'todo'))).toBeInstanceOf(BoardError);
  });

  it('bilinmeyen kart BoardError verir', () => {
    expect(thrown(() => std().move('C9', 'doing'))).toBeInstanceOf(BoardError);
  });

  it('bilinmeyen hedef sütun BoardError verir', () => {
    const b = std();
    b.addCard('x');
    expect(thrown(() => b.move('C1', 'nope'))).toBeInstanceOf(BoardError);
  });

  it('engelli kart taşınamaz ve BoardError verir', () => {
    const b = std();
    b.addCard('x');
    b.block('C1', 'bekliyor');
    expect(thrown(() => b.move('C1', 'doing'))).toBeInstanceOf(BoardError);
  });

  it('son sütundaki kart taşınamaz ve BoardError verir', () => {
    const b = std();
    b.addCard('x');
    b.move('C1', 'doing');
    b.move('C1', 'done');
    expect(thrown(() => b.move('C1', 'doing'))).toBeInstanceOf(BoardError);
  });

  it('örnek: üç kart eklenip ikisi doing e taşındıktan sonra üçüncüsünü taşımak WipLimitError verir', () => {
    const b = std();
    b.addCard('a');
    b.addCard('b');
    b.addCard('c');
    b.move('C1', 'doing');
    b.move('C2', 'doing');
    expect(thrown(() => b.move('C3', 'doing'))).toBeInstanceOf(WipLimitError);
  });

  it('taşınan kart hedef sütunun sonuna eklenir', () => {
    const b = std();
    b.addCard('a');
    b.addCard('b');
    b.move('C2', 'doing');
    b.move('C1', 'doing');
    expect(b.column('doing')).toEqual(['C2', 'C1']);
  });

  it('engelli kart hedef sütunun sınırına sayılır', () => {
    const b = std();
    b.addCard('a');
    b.addCard('b');
    b.addCard('c');
    b.move('C1', 'doing');
    b.move('C2', 'doing');
    b.block('C1', 'x');
    expect(thrown(() => b.move('C3', 'doing'))).toBeInstanceOf(WipLimitError);
  });

  it('engelli kart sınırı dolu hedefe taşınırsa BoardError verir, WipLimitError değil', () => {
    const b = std();
    b.addCard('a');
    b.addCard('b');
    b.addCard('c');
    b.move('C1', 'doing');
    b.move('C2', 'doing');
    b.block('C3', 'x');
    const e = thrown(() => b.move('C3', 'doing'));
    expect(e).toBeInstanceOf(BoardError);
    expect(e).not.toBeInstanceOf(WipLimitError);
  });

  it('sınırı dolu sütundan kart çıkarmak serbesttir; yalnız hedef sınırı kontrol edilir', () => {
    const b = std();
    b.addCard('a');
    b.addCard('b');
    b.addCard('c');
    b.move('C1', 'doing');
    b.move('C2', 'doing');
    b.move('C1', 'todo');
    expect(b.column('todo')).toEqual(['C3', 'C1']);
    expect(b.column('doing')).toEqual(['C2']);
  });
});

describe('block ve unblock', () => {
  it('boş gerekçeyle block BoardError verir', () => {
    const b = std();
    b.addCard('x');
    expect(thrown(() => b.block('C1', ''))).toBeInstanceOf(BoardError);
  });

  it('zaten engelli kartı yeniden engellemek BoardError verir', () => {
    const b = std();
    b.addCard('x');
    b.block('C1', 'a');
    expect(thrown(() => b.block('C1', 'b'))).toBeInstanceOf(BoardError);
  });

  it('engellenen kart sütununda kalır', () => {
    const b = std();
    b.addCard('x');
    b.block('C1', 'a');
    expect(b.column('todo')).toEqual(['C1']);
  });

  it('engelli olmayan kartın engelini kaldırmak BoardError verir', () => {
    const b = std();
    b.addCard('x');
    expect(thrown(() => b.unblock('C1'))).toBeInstanceOf(BoardError);
  });

  it('engeli kaldırılan kart tekrar taşınabilir', () => {
    const b = std();
    b.addCard('x');
    b.block('C1', 'a');
    b.unblock('C1');
    b.move('C1', 'doing');
    expect(b.column('doing')).toEqual(['C1']);
  });

  it('reddedilen block panodaki gerekçeyi değiştirmez', () => {
    const b = std();
    b.addCard('x');
    b.block('C1', 'a');
    thrown(() => b.block('C1', 'b'));
    expect(b.blocked()).toEqual([{ id: 'C1', reason: 'a' }]);
  });

  it('boş gerekçeyle reddedilen block kartı engellemez', () => {
    const b = std();
    b.addCard('x');
    thrown(() => b.block('C1', ''));
    expect(b.blocked()).toEqual([]);
  });
});

describe('column', () => {
  it('bilinmeyen sütun adı BoardError verir', () => {
    expect(thrown(() => std().column('nope'))).toBeInstanceOf(BoardError);
  });

  it('sütundaki kartları giriş sırasıyla döner', () => {
    const b = std();
    b.addCard('a');
    b.addCard('b');
    b.addCard('c');
    expect(b.column('todo')).toEqual(['C1', 'C2', 'C3']);
  });
});

describe('history', () => {
  it('yeni kartın geçmişi yalnızca ilk sütundur', () => {
    const b = std();
    b.addCard('x');
    expect(b.history('C1')).toEqual(['todo']);
  });

  it('geçmiş ziyaret edilen sütunları ilk sütundan başlayarak sırayla verir', () => {
    const b = std();
    b.addCard('x');
    b.move('C1', 'doing');
    b.move('C1', 'todo');
    b.move('C1', 'doing');
    expect(b.history('C1')).toEqual(['todo', 'doing', 'todo', 'doing']);
  });
});

describe('blocked', () => {
  it('hiçbir kart engelli değilken boş liste döner', () => {
    const b = std();
    b.addCard('x');
    expect(b.blocked()).toEqual([]);
  });

  it('engelli kartın kimliğini ve gerekçesini listeler', () => {
    const b = std();
    b.addCard('x');
    b.block('C1', 'bekliyor');
    expect(b.blocked()).toEqual([{ id: 'C1', reason: 'bekliyor' }]);
  });

  it('engelli kartları kart numarasına göre sayısal artan sırada listeler', () => {
    const b = new Board([{ name: 'a' }]);
    for (let i = 0; i < 10; i++) b.addCard('x');
    b.block('C10', 'x');
    b.block('C2', 'y');
    expect(b.blocked()).toEqual([
      { id: 'C2', reason: 'y' },
      { id: 'C10', reason: 'x' },
    ]);
  });

  it('engeli kaldırılan kart listeden çıkar', () => {
    const b = std();
    b.addCard('a');
    b.addCard('b');
    b.block('C1', 'a');
    b.block('C2', 'b');
    b.unblock('C1');
    expect(b.blocked()).toEqual([{ id: 'C2', reason: 'b' }]);
  });
});

describe('setWipLimit', () => {
  it('sınır artırılınca daha fazla kart sığar', () => {
    const b = std();
    b.addCard('a');
    b.addCard('b');
    b.addCard('c');
    b.move('C1', 'doing');
    b.move('C2', 'doing');
    expect(thrown(() => b.move('C3', 'doing'))).toBeInstanceOf(WipLimitError);
    b.setWipLimit('doing', 3);
    b.move('C3', 'doing');
    expect(b.column('doing')).toEqual(['C1', 'C2', 'C3']);
  });

  it('null sınırı sınırsız yapar', () => {
    const b = std();
    b.addCard('a');
    b.addCard('b');
    b.addCard('c');
    b.setWipLimit('doing', null);
    b.move('C1', 'doing');
    b.move('C2', 'doing');
    b.move('C3', 'doing');
    expect(b.column('doing')).toEqual(['C1', 'C2', 'C3']);
  });

  it('sınırı mevcut kart sayısının altına çekmek WipLimitError verir', () => {
    const b = std();
    b.addCard('a');
    b.addCard('b');
    b.move('C1', 'doing');
    b.move('C2', 'doing');
    expect(thrown(() => b.setWipLimit('doing', 1))).toBeInstanceOf(WipLimitError);
  });

  it('reddedilen setWipLimit sınırı değiştirmez', () => {
    const b = std();
    b.addCard('a');
    b.addCard('b');
    b.addCard('c');
    b.move('C1', 'doing');
    b.move('C2', 'doing');
    thrown(() => b.setWipLimit('doing', 1));
    expect(thrown(() => b.move('C3', 'doing'))).toBeInstanceOf(WipLimitError);
  });

  it('sınırı mevcut kart sayısına eşit yapmak kabul edilir ve sınır uygulanır', () => {
    const b = std();
    b.addCard('a');
    b.addCard('b');
    b.addCard('c');
    b.move('C1', 'doing');
    b.move('C2', 'doing');
    expect(() => b.setWipLimit('doing', 2)).not.toThrow();
    expect(thrown(() => b.move('C3', 'doing'))).toBeInstanceOf(WipLimitError);
  });
});

describe('bir hata fırlatan çağrı panoyu değiştirmez', () => {
  it('reddedilen move hiçbir sütunu veya geçmişi değiştirmez', () => {
    const b = std();
    b.addCard('a');
    b.addCard('b');
    b.addCard('c');
    b.move('C1', 'doing');
    b.move('C2', 'doing');
    thrown(() => b.move('C3', 'doing'));
    expect(b.column('todo')).toEqual(['C3']);
    expect(b.column('doing')).toEqual(['C1', 'C2']);
    expect(b.history('C3')).toEqual(['todo']);
  });
});
