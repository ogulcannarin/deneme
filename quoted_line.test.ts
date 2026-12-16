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
});
