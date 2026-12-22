import { describe, it, expect } from 'vitest';
import { isBalanced } from './brackets';

describe('isBalanced', () => {
  it('metin boş ise true döner', () => {
    expect(isBalanced('')).toBe(true);
  });
  it('bracket içermeyen metin true döner', () => {
    expect(isBalanced('abc 123')).toBe(true);
  });
  it('tek bir () [] {} çifti true döner', () => {
    expect(isBalanced('()')).toBe(true);
    expect(isBalanced('[]')).toBe(true);
    expect(isBalanced('{}')).toBe(true);
  });
  it('iç içe doğru kapanan parantezler true döner', () => {
    expect(isBalanced('([{}])')).toBe(true);
  });
  it('art arda doğru kapanan parantezler true döner', () => {
    expect(isBalanced('()[]{}')).toBe(true);
  });
  it('karışık iç içe parantezler true döner', () => {
    expect(isBalanced('{[()()]}')).toBe(true);
  });
  it('harflerin arasındaki parantezler doğru kapanırsa true döner', () => {
    expect(isBalanced('(a[b{c}d]e)f')).toBe(true);
  });
  it('1000 seviye iç içe doğru parantezler true döner', () => {
    expect(isBalanced('('.repeat(1000) + ')'.repeat(1000))).toBe(true);
  });
  it('yanlış tür ile kapanan ( ] durumunda false döner', () => {
    expect(isBalanced('(]')).toBe(false);
  });
  it('yanlış tür ile kapanan [ ) durumunda false döner', () => {
    expect(isBalanced('[)')).toBe(false);
  });
  it('yanlış tür ile kapanan { ) durumunda false döner', () => {
    expect(isBalanced('{)')).toBe(false);
  });
  it('yanlış tür ile kapanan ( } durumunda false döner', () => {
    expect(isBalanced('(}')).toBe(false);
  });
  it('sırası bozuk ([)] durumunda false döner', () => {
    expect(isBalanced('([)]')).toBe(false);
  });
  it('sırası bozuk {[}] durumunda false döner', () => {
    expect(isBalanced('{[}]')).toBe(false);
  });
  it('[(]) durumunda false döner', () => {
    expect(isBalanced('[(])')).toBe(false);
  });
  it('kapanmamış ( durumunda false döner', () => {
    expect(isBalanced('(')).toBe(false);
  });
  it('kapanmamış [ durumunda false döner', () => {
    expect(isBalanced('[')).toBe(false);
  });
  it('kapanmamış { durumunda false döner', () => {
    expect(isBalanced('{')).toBe(false);
  });
  it('açılışı olmayan ) durumunda false döner', () => {
    expect(isBalanced(')')).toBe(false);
  });
  it('açılışı olmayan ] durumunda false döner', () => {
    expect(isBalanced(']')).toBe(false);
  });
  it('açılışı olmayan } durumunda false döner', () => {
    expect(isBalanced('}')).toBe(false);
  });
  it('fazla kapanış ()) durumunda false döner', () => {
    expect(isBalanced('())')).toBe(false);
  });
  it('eksik kapanış (() durumunda false döner', () => {
    expect(isBalanced('(()')).toBe(false);
  });
  it('kapanıştan önce açılış }{ durumunda false döner', () => {
    expect(isBalanced('}{')).toBe(false);
  });
  it('kapanmamış bir parantez varken ())( durumunda false döner', () => {
    expect(isBalanced('())(')).toBe(false);
  });
  it('(){ durumunda false döner', () => {
    expect(isBalanced('(){')).toBe(false);
  });
  it('tek bir eksik kapanış 1000 seviyelik derin metinde false döner', () => {
    expect(isBalanced('('.repeat(1000) + ')'.repeat(999))).toBe(false);
  });
  it('parantez dışındaki karakterler sonucu değiştirmez', () => {
    expect(isBalanced('a(b)c')).toBe(true);
    expect(isBalanced('1+2*(3-4)')).toBe(true);
    expect(isBalanced('x y z')).toBe(true);
  });
  it('boşluk ve satır sonu karakterleri yok sayılır', () => {
    expect(isBalanced('( ) \n [ ]')).toBe(true);
    expect(isBalanced(' ( [ ] ) ')).toBe(true);
  });
  it('parantez dışındaki karakterler arasında geçerli çiftler true döner', () => {
    expect(isBalanced('a(b[c]d)e{f}g')).toBe(true);
  });
  it('parantez dışındaki karakterler varken eşleşmeyen parantez false döner', () => {
    expect(isBalanced('a(b]c')).toBe(false);
    expect(isBalanced('(a')).toBe(false);
  });
});
