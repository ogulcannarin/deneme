import { describe, it, expect } from 'vitest';
import { parseLine } from './quoted_line';
import { Table } from './quoted_table';

describe('parseLine', () => {
  it('virgülle ayrılmış alanları sırayla bir dizi olarak döndürür', () => {
    expect(parseLine('a,b,c')).toEqual(['a', 'b', 'c']);
  });

  it('tırnaklı alan içindeki virgül alanı bölmez', () => {
    expect(parseLine('"a,b",c')).toEqual(['a,b', 'c']);
  });

  it('tırnaklı alan içindeki iki çift tırnak tek bir çift tırnak karakteri üretir', () => {
    expect(parseLine('"say ""hi""",x')).toEqual(['say "hi"', 'x']);
  });

  it('kapanmamış tırnak RangeError fırlatır', () => {
    expect(() => parseLine('"abc,def')).toThrow(RangeError);
  });

  it('kapanış tırnağının ardından virgül veya satır sonu dışında karakter gelirse RangeError fırlatır', () => {
    expect(() => parseLine('"ab"c,d')).toThrow(RangeError);
  });

  it('kapanış tırnağının hemen ardından virgül gelen tırnaklı alan kabul edilir', () => {
    expect(parseLine('"ab",cd')).toEqual(['ab', 'cd']);
  });

  it('kapanış tırnağının hemen ardından satır sonu gelen tırnaklı son alan kabul edilir', () => {
    expect(parseLine('x,"ab"')).toEqual(['x', 'ab']);
  });

  it('boş tırnaklı alan boş string olarak okunur', () => {
    expect(parseLine('"",b')).toEqual(['', 'b']);
  });
});

describe('Table', () => {
  it('ilk satır başlıktır ve rows() başlık dışındaki veri satırlarının sayısını döndürür', () => {
    expect(new Table('a,b\n1,2\n3,4').rows()).toBe(2);
  });

  it('yalnız başlık içeren tablo rows() ile 0 döndürür', () => {
    expect(new Table('a,b').rows()).toBe(0);
  });

  it('satırlar \n karakteriyle ayrılır ve her satır bir veri satırıdır', () => {
    const t = new Table('a\n1\n2');
    expect(t.rows()).toBe(2);
    expect(t.column('a')).toEqual(['1', '2']);
  });

  it('boş satırlar atlanır ve veri satırı sayılmaz', () => {
    expect(new Table('a,b\n1,2\n\n3,4\n').rows()).toBe(2);
  });

  it('column adı verilen sütunun değerlerini satır sırasıyla döndürür', () => {
    expect(new Table('a,b\n1,2\n3,4').column('b')).toEqual(['2', '4']);
  });

  it('başlık alanı tırnaklıysa parseLine ile okunur ve virgül içeren ad ile bulunur', () => {
    expect(new Table('"x,y",z\n1,2').column('x,y')).toEqual(['1']);
  });

  it('tırnaklı veri alanındaki virgül alanı bölmez', () => {
    expect(new Table('name,note\nx,"a,b"').column('note')).toEqual(['a,b']);
  });

  it('var olmayan sütun adı için column RangeError fırlatır', () => {
    const t = new Table('a,b\n1,2');
    expect(() => t.column('c')).toThrow(RangeError);
  });

  it('başlıktan az alanlı veri satırı RangeError fırlatır', () => {
    expect(() => new Table('a,b\n1')).toThrow(RangeError);
  });

  it('başlıktan çok alanlı veri satırı RangeError fırlatır', () => {
    expect(() => new Table('a,b\n1,2,3')).toThrow(RangeError);
  });

  it('bozuk tırnaklı veri satırı RangeError fırlatır', () => {
    expect(() => new Table('a,b\n"x,1')).toThrow(RangeError);
  });

  it('bozuk tırnaklı başlık satırı RangeError fırlatır', () => {
    expect(() => new Table('a,"b\n1,2')).toThrow(RangeError);
  });

  it('columns() başlık satırındaki sütun adlarını başlık sırasıyla string dizisi olarak döndürür', () => {
    expect(new Table('a,b,c\n1,2,3').columns()).toEqual(['a', 'b', 'c']);
  });

  it('columns() tırnaklı başlık alanlarını parseLine ile okur ve virgül içeren adı tek alan olarak döndürür', () => {
    expect(new Table('"x,y",z\n1,2').columns()).toEqual(['x,y', 'z']);
  });

  it('columns() ile dönen diziyi değiştirmek tablonun sonraki columns() sonucunu değiştirmez', () => {
    const t = new Table('a,b\n1,2');
    const c = t.columns();
    c.push('zz');
    c[0] = 'q';
    expect(t.columns()).toEqual(['a', 'b']);
  });

  it('filter(name, value) adı name olan sütunda değeri tam olarak value olan veri satırlarını dosyadaki sırayla döndürür', () => {
    const t = new Table('name,city\nAnn,Paris\nBob,Rome\nCid,Paris');
    expect(t.filter('city', 'Paris')).toEqual([['Ann', 'Paris'], ['Cid', 'Paris']]);
  });

  it('filter eşleşme yoksa boş dizi döndürür', () => {
    const t = new Table('name,city\nAnn,Paris');
    expect(t.filter('city', 'Oslo')).toEqual([]);
  });

  it('filter karşılaştırması büyük-küçük harfe duyarlıdır', () => {
    const t = new Table('name,city\nAnn,Paris');
    expect(t.filter('city', 'paris')).toEqual([]);
  });

  it('filter alan değerlerini kırpmaz: boşluklu alan ile kırpılmış değer eşleşmez', () => {
    const t = new Table('a\n Paris');
    expect(t.filter('a', 'Paris')).toEqual([]);
  });

  it('filter tırnaklı alanın içindeki virgüllü değeri tam olarak eşleştirir', () => {
    const t = new Table('name,note\nx,"a,b"\ny,c');
    expect(t.filter('note', 'a,b')).toEqual([['x', 'a,b']]);
  });

  it('filter başlıkta olmayan sütun adı için RangeError fırlatır', () => {
    const t = new Table('a,b\n1,2');
    expect(() => t.filter('c', '1')).toThrow(RangeError);
  });

  it('filter her satırı o satırın tüm alan dizisi olarak döndürür', () => {
    const t = new Table('a,b,c\n1,2,3');
    expect(t.filter('b', '2')).toEqual([['1', '2', '3']]);
  });

  it('filter veri satırı yoksa boş dizi döndürür', () => {
    const t = new Table('a,b');
    expect(t.filter('a', '1')).toEqual([]);
  });

  it('filter boş string değeri boş alanla eşleşir', () => {
    const t = new Table('a,b\n,1\nx,2');
    expect(t.filter('a', '')).toEqual([['', '1']]);
  });
});

describe('toCsv', () => {
  it('toCsv: başlık satırı ardından her veri satırı sırasıyla, satırlar \n ile ayrılmış ve sonunda satır sonu olmadan döner', () => {
    expect(new Table('a,b\n1,2\n3,4').toCsv()).toBe('a,b\n1,2\n3,4');
  });

  it('toCsv çıktısı yeniden new Table ile okunduğunda columns, rows, column ve filter sonuçları aynı kalır', () => {
    const t = new Table('name,city,note\nAnn,Paris,"a,b"\nBob,"Ro""me", x');
    const u = new Table(t.toCsv());
    expect(u.columns()).toEqual(t.columns());
    expect(u.rows()).toBe(t.rows());
    expect(u.column('city')).toEqual(t.column('city'));
    expect(u.filter('note', 'a,b')).toEqual(t.filter('note', 'a,b'));
    expect(u.filter('city', 'Paris')).toEqual(t.filter('city', 'Paris'));
  });

  it('virgül içeren alan çift tırnak içine alınır ve virgül içeren alan çift tırnak içine alınır', () => {
    expect(new Table('name,note\nx,"a,b"').toCsv()).toBe('name,note\nx,"a,b"');
  });

  it('çift tırnak içeren alan her çift tırnağı iki çift tırnak olarak yazılarak çift tırnak içine alınır', () => {
    expect(new Table('a,b\nx,"say ""hi"""').toCsv()).toBe('a,b\nx,"say ""hi"""');
  });

  it('virgül içeren başlık adı çift tırnak içine alınır ve okununca aynı kalır', () => {
    const t = new Table('"x,y",z\n1,2');
    expect(t.toCsv()).toBe('"x,y",z\n1,2');
    expect(new Table(t.toCsv()).columns()).toEqual(['x,y', 'z']);
  });

  it('alan değerleri baştaki ve sondaki boşlukları korur ve boş alan olduğu gibi yazılır', () => {
    expect(new Table('a,b\n x ,y ').toCsv()).toBe('a,b\n x ,y ');
    expect(new Table('a,b\n,1').toCsv()).toBe('a,b\n,1');
  });

  it('veri satırı olmayan tablonun toCsv sonucu yalnız başlık satırıdır', () => {
    expect(new Table('a,b').toCsv()).toBe('a,b');
  });

  it('tek alanlı boş satır çift tırnak içinde yazılır ve okunduğunda satır kaybolmaz', () => {
    const t = new Table('a\n""');
    expect(t.rows()).toBe(1);
    expect(t.toCsv()).toBe('a\n""');
    expect(new Table(t.toCsv()).rows()).toBe(1);
  });

  it('toCsv tabloyu değiştirmez ve art arda çağrılar aynı sonucu verir', () => {
    const t = new Table('a,b\n1,2');
    expect(t.toCsv()).toBe(t.toCsv());
    expect(t.rows()).toBe(1);
    expect(t.columns()).toEqual(['a', 'b']);
  });
});
