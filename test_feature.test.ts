import { describe, it, expect } from 'vitest';
import { parseLine } from './csv_line';
import { Table } from './csv_table';

describe('parseLine', () => {
  it('ayırıcı virgüllere göre alanları böler', () => {
    expect(parseLine('a,b,c')).toEqual(['a', 'b', 'c']);
  });

  it('çift tırnaklı alan içindeki virgül alanın değerinde kalır', () => {
    expect(parseLine('"a,b",c')).toEqual(['a,b', 'c']);
  });

  it('tırnaklı alan içindeki iki çift tırnak tek bir çift tırnak üretir', () => {
    expect(parseLine('"say ""hi""",x')).toEqual(['say "hi"', 'x']);
  });

  it('tırnaklı boş alan boş dize olur', () => {
    expect(parseLine('"",x')).toEqual(['', 'x']);
  });

  it('satır sonundaki virgül boş son alan üretir', () => {
    expect(parseLine('a,')).toEqual(['a', '']);
  });

  it('kapanmamış tırnak RangeError fırlatır', () => {
    expect(() => parseLine('"abc,d')).toThrow(RangeError);
  });

  it('kapanış tırnağından sonra virgül veya satır sonu dışında karakter gelirse RangeError fırlatır', () => {
    expect(() => parseLine('"ab"c,d')).toThrow(RangeError);
  });

  it('kapanış tırnağından sonra satır sonu gelirse hata vermez', () => {
    expect(parseLine('"ab"')).toEqual(['ab']);
  });
});

describe('Table', () => {
  it('ilk satır başlık, \n ile ayrılan sonraki satırlar veri ve rows() veri satır sayısını verir', () => {
    const t = new Table('a,b\n1,2\n3,4');
    expect(t.rows()).toBe(2);
  });

  it('column(ad) başlık hariç yalnızca veri satırlarındaki değerleri satır sırasıyla verir', () => {
    const t = new Table('a,b\n1,2\n3,4');
    expect(t.column('a')).toEqual(['1', '3']);
    expect(t.column('b')).toEqual(['2', '4']);
  });

  it('boş satırlar veri satırı sayılmaz', () => {
    const t = new Table('a,b\n1,2\n\n3,4\n');
    expect(t.rows()).toBe(2);
  });

  it('tırnaklı veri alanındaki virgül column sonucunda alanın değerinde kalır', () => {
    const t = new Table('name,note\nx,"a,b"\n');
    expect(t.column('note')).toEqual(['a,b']);
  });

  it('tırnaklı başlık adı column ile bulunur', () => {
    const t = new Table('"a,b",c\n1,2');
    expect(t.column('a,b')).toEqual(['1']);
  });

  it('başlıktan farklı alan sayılı veri satırı RangeError fırlatır', () => {
    expect(() => new Table('a,b\n1')).toThrow(RangeError);
    expect(() => new Table('a,b\n1,2,3')).toThrow(RangeError);
  });

  it('yalnızca başlık olan tabloda rows() 0 döner', () => {
    expect(new Table('a,b').rows()).toBe(0);
  });

  it('olmayan sütun adı için column RangeError fırlatır', () => {
    const t = new Table('a,b\n1,2');
    expect(() => t.column('c')).toThrow(RangeError);
  });

  it('veri satırındaki kapanmamış tırnak RangeError olarak yayılır', () => {
    expect(() => new Table('a,b\n"x,2')).toThrow(RangeError);
  });
});
