import { describe, it, expect } from 'vitest';
import { matches } from './glob_match';

describe('tam eşleşme', () => {
  it('boş desen boş metinle eşleşir', () => {
    expect(matches('', '')).toBe(true);
  });
  it('harfleri aynı olan desen ve metin eşleşir', () => {
    expect(matches('abc', 'abc')).toBe(true);
  });
  it('desen metnin yalnızca bir parçasıysa (sonek fazlalığı) false döner', () => {
    expect(matches('abc', 'abcd')).toBe(false);
  });
  it('desen metnin yalnızca bir parçasıysa (önek fazlalığı) false döner', () => {
    expect(matches('abc', 'xabc')).toBe(false);
  });
});

describe('? joker karakteri', () => {
  it('? tam bir karakterle eşleşir', () => {
    expect(matches('?', 'a')).toBe(true);
  });
  it('? boş metinle eşleşmez', () => {
    expect(matches('?', '')).toBe(false);
  });
  it('? iki karakterlik metinle tek başına eşleşmez', () => {
    expect(matches('?', 'ab')).toBe(false);
  });
  it('a?c deseni abc metniyle eşleşir', () => {
    expect(matches('a?c', 'abc')).toBe(true);
  });
  it('?? deseni iki karakterlik metinle eşleşir', () => {
    expect(matches('??', 'ab')).toBe(true);
  });
});

describe('* joker karakteri', () => {
  it('* tek başına boş metinle eşleşir (sıfır karakter)', () => {
    expect(matches('*', '')).toBe(true);
  });
  it('* tek başına herhangi bir metinle eşleşir', () => {
    expect(matches('*', 'herhangi bir metin')).toBe(true);
  });
  it('a* deseni sıfır karakterle a metnine eşleşir', () => {
    expect(matches('a*', 'a')).toBe(true);
  });
  it('*c deseni abc metniyle eşleşir', () => {
    expect(matches('*c', 'abc')).toBe(true);
  });
  it('*c deseni abd metniyle eşleşmez', () => {
    expect(matches('*c', 'abd')).toBe(false);
  });
  it('a*b*c deseni aXXbYc metniyle eşleşir', () => {
    expect(matches('a*b*c', 'aXXbYc')).toBe(true);
  });
  it('çok sayıda * içeren desen eşleşir', () => {
    expect(matches('*'.repeat(2000), 'x'.repeat(2000))).toBe(true);
  });
});

describe('diğer karakterler', () => {
  it('[ karakteri sıradan bir karakterdir ve kendisiyle eşleşir', () => {
    expect(matches('[a]', '[a]')).toBe(true);
  });
  it('[ karakteri bir karakter sınıfı gibi davranmaz', () => {
    expect(matches('[a]', 'a')).toBe(false);
  });
});

describe('ters eğik çizgi kaçışı', () => {
  it('\\* deseni gerçek yıldız karakteriyle eşleşir', () => {
    expect(matches('\\*', '*')).toBe(true);
  });
  it('\\* deseni a metniyle eşleşmez', () => {
    expect(matches('\\*', 'a')).toBe(false);
  });
  it('\\* deseni joker değildir ve ab metniyle eşleşmez', () => {
    expect(matches('\\*', 'ab')).toBe(false);
  });
  it('\\? deseni gerçek soru işareti karakteriyle eşleşir', () => {
    expect(matches('\\?', '?')).toBe(true);
  });
  it('\\? deseni a metniyle eşleşmez', () => {
    expect(matches('\\?', 'a')).toBe(false);
  });
  it('\\\\ deseni tek ters eğik çizgi içeren metinle eşleşir', () => {
    expect(matches('\\\\', '\\')).toBe(true);
  });
  it('\\a deseni sıradan a karakteriyle eşleşir', () => {
    expect(matches('\\a', 'a')).toBe(true);
  });
});

describe('hatalı desen', () => {
  it('tek ters eğik çizgiyle biten desen RangeError fırlatır (metin eşleşmese bile)', () => {
    expect(() => matches('a\\', 'b')).toThrow(RangeError);
  });
  it('yalnızca tek ters eğik çizgiden oluşan desen RangeError fırlatır', () => {
    expect(() => matches('\\', '')).toThrow(RangeError);
  });
});

describe('uzun girdiler', () => {
  it('2000 karakterlik desen ve metin üstel süre almadan false döner', () => {
    const pattern = '*a'.repeat(999) + '*b';
    const text = 'a'.repeat(2000);
    expect(matches(pattern, text)).toBe(false);
  });
  it('2000 karakterlik yıldızlı desen uzun metinle üstel süre almadan true döner', () => {
    const pattern = '*a'.repeat(1000);
    const text = 'a'.repeat(2000);
    expect(matches(pattern, text)).toBe(true);
  });
});
