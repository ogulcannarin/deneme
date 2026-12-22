import { describe, it, expect } from 'vitest';
import { slugify, uniqueSlug } from './title_slug';

describe('slugify', () => {
  it('Türkçe büyük harfler ASCII karşılığına çevrilir: ÇĞIİÖŞÜ → cgiiosu', () => {
    expect(slugify('ÇĞIİÖŞÜ')).toBe('cgiiosu');
  });

  it('Türkçe küçük harfler ASCII karşılığına çevrilir: çğıöşü → cgiosu', () => {
    expect(slugify('çğıöşü')).toBe('cgiosu');
  });

  it('Türkçe harfler sadeleştirildikten sonra metin küçük harfe çevrilir: ABC Ü → abc-u', () => {
    expect(slugify('ABC Ü')).toBe('abc-u');
  });

  it('örnek: Merhaba Dünya! → merhaba-dunya', () => {
    expect(slugify('Merhaba Dünya!')).toBe('merhaba-dunya');
  });

  it('a-z ve 0-9 dışındaki ardışık karakterler tek tire olur: a--b  c!!d → a-b-c-d', () => {
    expect(slugify('a--b  c!!d')).toBe('a-b-c-d');
  });

  it('baştaki ve sondaki tireler atılır: !!hello world!! → hello-world', () => {
    expect(slugify('!!hello world!!')).toBe('hello-world');
  });

  it('rakamlar korunur: 2024 yılı 5 test → 2024-yili-5-test', () => {
    expect(slugify('2024 yılı 5 test')).toBe('2024-yili-5-test');
  });

  it('harf olmayan karakter ayırıcıdır ve sondaki ayırıcı atılır: café → caf', () => {
    expect(slugify('café')).toBe('caf');
  });

  it('sonuç boşsa yazi döner: !!! → yazi', () => {
    expect(slugify('!!!')).toBe('yazi');
  });

  it('boş metin yazi döner: boş metin → yazi', () => {
    expect(slugify('')).toBe('yazi');
  });

  it('sonuç boşken maxLength 1 ise yazi değişmeden döner: !!! ve 1 → yazi', () => {
    expect(slugify('!!!', 1)).toBe('yazi');
  });

  it('sonuç maxLength ile tam eşitse kesilmez: bir iki üç dört ve 15 → bir-iki-uc-dort', () => {
    expect(slugify('bir iki üç dört', 15)).toBe('bir-iki-uc-dort');
  });

  it('uzun sonuçta en uzun tam kelime dizisi alınır: bir iki üç dört ve 14 → bir-iki-uc', () => {
    expect(slugify('bir iki üç dört', 14)).toBe('bir-iki-uc');
  });

  it('örnek: bir iki üç dört ve 9 → bir-iki', () => {
    expect(slugify('bir iki üç dört', 9)).toBe('bir-iki');
  });

  it('maxLength 10 ile tam sığan kelime dizisi alınır: bir iki üç dört ve 10 → bir-iki-uc', () => {
    expect(slugify('bir iki üç dört', 10)).toBe('bir-iki-uc');
  });

  it('ilk kelime sığmıyorsa ilk maxLength karakteri alınır: merhaba dunya ve 3 → mer', () => {
    expect(slugify('merhaba dunya', 3)).toBe('mer');
  });

  it('ilk kelime sığmıyorsa maxLength 1 ile ilk karakter alınır: ab cd ve 1 → a', () => {
    expect(slugify('ab cd', 1)).toBe('a');
  });

  it('maxLength 1 kabul edilir: a ve 1 → a', () => {
    expect(slugify('a', 1)).toBe('a');
  });

  it('varsayılan maxLength 60 kullanılır: 30 a, 30 b, 10 c kelimeleri → 30 a', () => {
    const title = 'a'.repeat(30) + ' ' + 'b'.repeat(30) + ' ' + 'c'.repeat(10);
    expect(slugify(title)).toBe('a'.repeat(30));
  });

  it('maxLength 61 verilirse ilk iki kelime alınır: 30 a, 30 b, 10 c ve 61 → 30 a tire 30 b', () => {
    const title = 'a'.repeat(30) + ' ' + 'b'.repeat(30) + ' ' + 'c'.repeat(10);
    expect(slugify(title, 61)).toBe('a'.repeat(30) + '-' + 'b'.repeat(30));
  });

  it('maxLength 0 RangeError fırlatır', () => {
    expect(() => slugify('abc', 0)).toThrow(RangeError);
  });

  it('maxLength -5 RangeError fırlatır', () => {
    expect(() => slugify('abc', -5)).toThrow(RangeError);
  });
});

describe('uniqueSlug', () => {
  it('temel slug taken içinde yoksa slugify sonucu döner: Merhaba Dünya → merhaba-dunya', () => {
    expect(uniqueSlug('Merhaba Dünya', [], 60)).toBe('merhaba-dunya');
  });

  it('temel slug taken içindeyse -2 eklenir: merhaba-dunya taken → merhaba-dunya-2', () => {
    expect(uniqueSlug('Merhaba Dünya', ['merhaba-dunya'], 60)).toBe('merhaba-dunya-2');
  });

  it('-2 de doluysa -3 döner: merhaba-dunya ve merhaba-dunya-2 taken → merhaba-dunya-3', () => {
    expect(uniqueSlug('Merhaba Dünya', ['merhaba-dunya', 'merhaba-dunya-2'], 60)).toBe('merhaba-dunya-3');
  });

  it('taken bir Set gibi Iterable olabilir: Set içinde merhaba-dunya → merhaba-dunya-2', () => {
    expect(uniqueSlug('Merhaba Dünya', new Set(['merhaba-dunya']), 60)).toBe('merhaba-dunya-2');
  });

  it('örnek: bir iki üç, taken bir-iki-uc, maxLength 10 → bir-iki-2', () => {
    expect(uniqueSlug('bir iki üç', ['bir-iki-uc'], 10)).toBe('bir-iki-2');
  });

  it('örnek devamı: bir-iki-uc ve bir-iki-2 taken, maxLength 10 → bir-iki-3', () => {
    expect(uniqueSlug('bir iki üç', ['bir-iki-uc', 'bir-iki-2'], 10)).toBe('bir-iki-3');
  });

  it('kök ek dahil maxLength olacak şekilde kısaltılır: abcdefghij taken, maxLength 10 → abcdefgh-2', () => {
    expect(uniqueSlug('abcdefghij', ['abcdefghij'], 10)).toBe('abcdefgh-2');
  });

  it('kök ek uzunluğu kadar kısaltılır: abcdef taken ve abcd-2..abcd-9 taken, maxLength 6 → abc-10', () => {
    const taken = ['abcdef', 'abcd-2', 'abcd-3', 'abcd-4', 'abcd-5', 'abcd-6', 'abcd-7', 'abcd-8', 'abcd-9'];
    expect(uniqueSlug('abcdef', taken, 6)).toBe('abc-10');
  });

  it('kök 1 karaktere kısaltılabilir: ab taken, maxLength 3 → a-2', () => {
    expect(uniqueSlug('ab', ['ab'], 3)).toBe('a-2');
  });

  it('taken yalnızca tam eşleşmeyi çakışma sayar: ab taken değilse ab-2 varken ab döner', () => {
    expect(uniqueSlug('ab', ['ab-2'], 10)).toBe('ab');
  });

  it('ek maxLength ile eşitse RangeError fırlatır: ab taken, maxLength 2', () => {
    expect(() => uniqueSlug('ab', ['ab'], 2)).toThrow(RangeError);
  });

  it('ek maxLength den uzunsa RangeError fırlatır: a taken, maxLength 1', () => {
    expect(() => uniqueSlug('ab', ['a'], 1)).toThrow(RangeError);
  });

  it('taken değilse maxLength 1 ile kısaltılmış temel slug döner: ab ve 1 → a', () => {
    expect(uniqueSlug('ab', [], 1)).toBe('a');
  });

  it('maxLength 0 RangeError fırlatır', () => {
    expect(() => uniqueSlug('abc', [], 0)).toThrow(RangeError);
  });

  it('boş slug yazi kabul edilir: !!! taken yazi → yazi-2', () => {
    expect(uniqueSlug('!!!', ['yazi'], 60)).toBe('yazi-2');
  });
});
