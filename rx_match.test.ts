import { it, expect } from 'vitest';
import { parse, PatternError } from './rx_syntax';
import { compile } from './rx_program';
import { run } from './rx_match';
import { expand } from './rx_replace';
import { Pattern } from './rx_pattern';

const B = String.fromCharCode(92);
const NL = String.fromCharCode(10);
const CR = String.fromCharCode(13);
const TAB = String.fromCharCode(9);
const FF = String.fromCharCode(12);
const VT = String.fromCharCode(11);

function thrown(f: () => unknown): unknown {
  try { f(); } catch (e) { return e; }
  return undefined;
}

function first(p: string, t: string): string | null {
  const m = new Pattern(p).exec(t);
  return m === null ? null : m.text;
}

function matchOf(p: string, t: string) {
  const m = new Pattern(p).exec(t);
  if (m === null) throw new Error('no match');
  return m;
}

function checkSyntaxError(src: string): void {
  const e = thrown(() => parse(src));
  expect(e).toBeInstanceOf(PatternError);
  const pos = (e as PatternError).position;
  expect(pos).toBeGreaterThanOrEqual(0);
  expect(pos).toBeLessThanOrEqual(src.length);
}

it('parse geçerli bir deseni hata fırlatmadan ağaca çevirir ve run a(b|c)+ deseninin xabcb içinde abcb bulmasını sağlar', () => {
  expect(run(compile(parse('a(b|c)+')), 'xabcb', 0)?.text).toBe('abcb');
});

it('Geçersiz desen PatternError (Error alt sınıfı) fırlatır ve position 0 ile desen uzunluğu arasındadır', () => {
  const bad = ['(a', 'a)', '[abc', '[]', '[z-a]', '*a', 'a**', '(|*)', 'a{3,2}', 'a{1001}', 'a' + B, B + 'q', B + '1', '(?<x>a)(?<x>b)'];
  for (const src of bad) checkSyntaxError(src);
  expect(thrown(() => parse('(a'))).toBeInstanceOf(Error);
});

it('Kapanmamış ya da fazladan parantez (a, (?:a, a)) PatternError fırlatır', () => {
  for (const src of ['(a', '(?:a', 'a)']) expect(thrown(() => parse(src))).toBeInstanceOf(PatternError);
});

it('Kapanmamış karakter kümesi [abc] PatternError fırlatır', () => {
  expect(thrown(() => parse('[abc'))).toBeInstanceOf(PatternError);
});

it('Boş karakter kümesi [] PatternError fırlatır', () => {
  expect(thrown(() => parse('[]'))).toBeInstanceOf(PatternError);
});

it('Ters aralık [z-a] PatternError fırlatır; [a-a] tek karakterlik aralık olarak kabul edilir', () => {
  expect(thrown(() => parse('[z-a]'))).toBeInstanceOf(PatternError);
  expect(first('[a-a]', 'xa')).toBe('a');
});

it('Tekrar edecek bir şeyi olmayan niceleyici (*a, a**, (|*)) PatternError fırlatır', () => {
  for (const src of ['*a', 'a**', '(|*)']) expect(thrown(() => parse(src))).toBeInstanceOf(PatternError);
});

it('n > m ya da 1000 üstü sayı içeren {n,m} PatternError fırlatır; a{1000} ve a{1,1000} kabul edilir', () => {
  for (const src of ['a{3,2}', 'a{1001}', 'a{2,1001}']) expect(thrown(() => parse(src))).toBeInstanceOf(PatternError);
  expect(first('a{1000}', 'a'.repeat(1000))).toBe('a'.repeat(1000));
  expect(first('a{1,1000}', 'a'.repeat(1001))).toBe('a'.repeat(1000));
});

it('Desen sonunda tek ters eğik çizgi PatternError fırlatır', () => {
  expect(thrown(() => parse('a' + B))).toBeInstanceOf(PatternError);
});

it('Bilinmeyen harf ya da rakam kaçışı PatternError fırlatır', () => {
  expect(thrown(() => parse(B + 'q'))).toBeInstanceOf(PatternError);
  expect(thrown(() => parse(B + '1'))).toBeInstanceOf(PatternError);
});

it('Aynı grup adının iki kez kullanılması PatternError fırlatır', () => {
  expect(thrown(() => parse('(?<x>a)(?<x>b)'))).toBeInstanceOf(PatternError);
});

it('Geçerli niceleyici biçiminde olmayan { düz karakterdir: a{,2}, a{x} ve a{1 kendileri gibi eşleşir', () => {
  expect(new Pattern('a{,2}').test('a{,2}')).toBe(true);
  expect(first('a{x}', 'a{x}')).toBe('a{x}');
  expect(first('a{1', 'a{1')).toBe('a{1');
});

it('Nokta her karakterle eşleşir ama satır sonu ile eşleşmez; düz karakterler metinde bulunur', () => {
  expect(first('a.c', 'xabc')).toBe('abc');
  expect(new Pattern('a.c').test('a' + NL + 'c')).toBe(false);
});

it('Köşeli parantez kümesi ve aralık [a-z] doğru karakteri bulur', () => {
  expect(first('[abc]', 'xxb')).toBe('b');
  expect(first('[a-z]+', 'A1xyz9')).toBe('xyz');
});

it('Olumsuz küme [^ab] listelenmeyen ilk karakteri bulur', () => {
  expect(first('[^ab]', 'abc')).toBe('c');
});

it('Rakam sınıfı (d) yalnız ASCII rakamlarını ayırır; D kalan karakterleri alır', () => {
  expect(first(B + 'd+', 'ab123')).toBe('123');
  expect(first(B + 'D+', '12ab3')).toBe('ab');
  expect(first(B + 'd', String.fromCharCode(0x663))).toBe(null);
});

it('Kelime sınıfı (w) ASCII harf, rakam ve alt çizgiyi kapsar; W kalan karakterleri kapsar', () => {
  expect(first(B + 'w+', '  a_9 ')).toBe('a_9');
  expect(first(B + 'W+', 'ab-#c')).toBe('-#');
});

it('Boşluk sınıfı (s) boşluk, sekme, satır sonu, satır başı, form besleme ve dikey sekmeyi kapsar; S diğerlerini', () => {
  expect(new Pattern('^' + B + 's+$').test(' ' + TAB + NL + CR + FF + VT)).toBe(true);
  expect(first(B + 'S+', ' ' + TAB + 'ab')).toBe('ab');
});

it('karakter kümesi içinde rakam sınıfı ile alt çizgi ve olumsuz boşluk sınıfı çalışır', () => {
  expect(first('[' + B + 'd_]+', 'x1_2')).toBe('1_2');
  expect(first('[^' + B + 's]+', ' ab ')).toBe('ab');
});

it('Sekme, satır sonu ve satır başı kaçışları ilgili karakterleri eşleştirir', () => {
  expect(new Pattern('a' + B + 'tb' + B + 'nc' + B + 'rd').test('a' + TAB + 'b' + NL + 'c' + CR + 'd')).toBe(true);
});

it('Noktalama önündeki ters eğik çizgi o karakteri değişmez biçimde eşleştirir', () => {
  expect(first('a' + B + '.b', 'axb a.b')).toBe('a.b');
  expect(first(B + '(' + B + '$' + B + ')', 'x($)')).toBe('($)');
});

it('^ yalnız metnin başında, $ yalnız metnin sonunda eşleşir', () => {
  expect(new Pattern('^a').test('ba')).toBe(false);
  expect(new Pattern('a$').test('ab')).toBe(false);
  expect(new Pattern('^a$').test('a')).toBe(true);
});

it('Kelime sınırı (b) sınır noktasında, sınır olmayan (B) yerde eşleşir', () => {
  expect(new Pattern(B + 'bcat' + B + 'b').findAll('cat concat cat').map((m) => m.index)).toEqual([0, 11]);
  expect(new Pattern(B + 'Ba').exec('ba')?.index).toBe(1);
});

it('Kelime sınırları yalnız ASCII harf, rakam ve alt çizgiyi kelime karakteri sayar', () => {
  expect(new Pattern(B + 'bx').exec(String.fromCharCode(233) + 'x')?.index).toBe(1);
});

it('Yakalayan grup (...) yakalar, (?:...) yakalamaz, (?<ad>...) adlı yakalar', () => {
  const m = matchOf('(a)(?:b)(?<c>c)', 'abc');
  expect(m.groups).toEqual(['a', 'c']);
  expect(m.named).toEqual({ c: 'c' });
});

it('Seçenekler soldan sağa denenir; (a|ab)(c|bcd)(d*) abcd üzerinde groups a, bcd, boş metin verir', () => {
  const m = matchOf('(a|ab)(c|bcd)(d*)', 'abcd');
  expect(m.text).toBe('abcd');
  expect(m.groups).toEqual(['a', 'bcd', '']);
});

it('Niceleyiciler *, +, ?, {n}, {n,} ve {n,m} doğru sayıda tekrar eder', () => {
  expect(first('a*', 'aaa')).toBe('aaa');
  expect(first('a+', 'baaa')).toBe('aaa');
  expect(first('ab?c', 'ac')).toBe('ac');
  expect(first('a{2}', 'aaa')).toBe('aa');
  expect(first('a{2,}', 'aaaa')).toBe('aaaa');
  expect(first('a{1,3}', 'aaaaa')).toBe('aaa');
  expect(first('a{0}b', 'b')).toBe('b');
});

it('Tembel niceleyiciler (*?, +?, ??, {n,m}?) en az tekrarı tercih eder', () => {
  expect(first('a*?', 'aaa')).toBe('');
  expect(first('a+?', 'aaa')).toBe('a');
  expect(first('a??b', 'ab')).toBe('ab');
  expect(first('a{2,3}?', 'aaaaa')).toBe('aa');
});

it('run ile from ve sonrasında başlayan en soldaki eşleşme bulunur', () => {
  expect(new Pattern('b').exec('abcb')?.index).toBe(1);
  expect(new Pattern('b').exec('abcb', 2)?.index).toBe(3);
});

it('Aynı başlangıçta önce soldaki seçenek denenir; açgözlü niceleyici önce çok tekrarı dener', () => {
  expect(first('x|xy', 'xy')).toBe('x');
  expect(first('xy|x', 'xy')).toBe('xy');
  expect(first('a+', 'aaa')).toBe('aaa');
});

it('run doğrudan derlenmiş programda x|xy desenini xy üzerinde x olarak bulur', () => {
  expect(run(compile(parse('x|xy')), 'xy', 0)?.text).toBe('x');
});

it('Çakışan gruplarda açgözlü ve tembel niceleyiciler tekrar sayılarını sırayla seçer', () => {
  expect(new Pattern('(a*)(a*)').exec('aa')?.groups).toEqual(['aa', '']);
  expect(new Pattern('(a*?)(a*)').exec('aa')?.groups).toEqual(['', 'aa']);
});

it('Match alanları: index ve end UTF-16 ofsetleri, text eşleşen metin, groups ve named değerleri doğru doldurur', () => {
  expect(new Pattern('a(b)').exec('xab')).toEqual({ index: 1, end: 3, text: 'ab', groups: ['b'], named: {} });
});

it('Eşleşmeyen yakalayan grup groups içinde null, eşleşmeyen adlı grup named içinde null olur', () => {
  const m1 = new Pattern('(a)|(?<b>b)').exec('b');
  expect(m1?.groups).toEqual([null, 'b']);
  expect(m1?.named).toEqual({ b: 'b' });
  const m2 = new Pattern('(?<x>a)|(?<y>b)').exec('b');
  expect(m2?.named).toEqual({ x: null, y: 'b' });
});

it('Yüzey çiftli karakter iki UTF-16 birimi sayılır; sonraki b karakteri index 2 ve end 3 alır', () => {
  const m = new Pattern('b').exec(String.fromCodePoint(0x1F600) + 'b');
  expect(m?.index).toBe(2);
  expect(m?.end).toBe(3);
});

it('Tekrarlanan bir grup groups içinde son turdaki değeri verir', () => {
  expect(new Pattern('(a|b)+').exec('abab')?.groups).toEqual(['b']);
});

it('^, $ ve kelime sınırı bütün metne göre değerlendirilir; from değerine göre değil', () => {
  expect(new Pattern('^b').exec('ab', 1)).toBeNull();
  expect(new Pattern(B + 'bb').exec('ab', 1)).toBeNull();
  expect(new Pattern('a$').exec('aa', 0)?.index).toBe(1);
});

it('(a+)+b deseni 5000 a karakteri içeren metinde null döndürür (üstel süre yok)', () => {
  expect(new Pattern('(a+)+b').exec('a'.repeat(5000))).toBeNull();
});

it('expand grup numarasını, adlı grubu ve tüm eşleşmeyi doğru yerleştirir: $1, $<ad>, $&', () => {
  const m = matchOf('(a)(?<w>b)', 'xab');
  expect(expand('$1|$<w>|$&', m)).toBe('a|b|ab');
});

it('expand iki dolar işaretini tek dolar yapar; $$1 metni $1 olur', () => {
  const m = matchOf('a', 'a');
  expect(expand('$$1', m)).toBe('$1');
  expect(expand('$$', m)).toBe('$');
});

it('expand iki haneli grup numarasını o grup varsa okur, yoksa tek haneli okur', () => {
  const m10 = matchOf('(a)(b)(c)(d)(e)(f)(g)(h)(i)(j)', 'abcdefghij');
  expect(expand('$10', m10)).toBe('j');
  const m1 = matchOf('(a)', 'a');
  expect(expand('$10', m1)).toBe('a0');
});

it('expand katılmayan grubu boş metin yapar', () => {
  expect(expand('[$2]', matchOf('(a)(b)?', 'a'))).toBe('[]');
});

it('expand olmayan grup numarası ya da adı için PatternError fırlatır; position şablondaki $ yeridir', () => {
  const m = matchOf('(a)', 'a');
  const e1 = thrown(() => expand('x$3', m));
  expect(e1).toBeInstanceOf(PatternError);
  expect((e1 as PatternError).position).toBe(1);
  const e2 = thrown(() => expand('$<nope>', m));
  expect(e2).toBeInstanceOf(PatternError);
  expect((e2 as PatternError).position).toBe(0);
});

it('expand başka dolar kodlarını aynen bırakır; $0 grup değil, sabit $0 metnidir', () => {
  const m = matchOf('(a)', 'a');
  expect(expand('$x $ $0', m)).toBe('$x $ $0');
  expect(expand('a$', m)).toBe('a$');
});

it('Geçersiz desenle new Pattern PatternError fırlatır', () => {
  expect(thrown(() => new Pattern('('))).toBeInstanceOf(PatternError);
});

it('test metnin herhangi bir yerinde eşleşme varsa true, yoksa false döndürür', () => {
  expect(new Pattern('b+').test('abbc')).toBe(true);
  expect(new Pattern('b+').test('xyz')).toBe(false);
});

it('exec from verilmezse 0 konumundan başlar; verilirse o konumdan arar', () => {
  expect(new Pattern('ab').exec('abab')?.index).toBe(0);
  expect(new Pattern('ab').exec('abab', 1)?.index).toBe(2);
});

it('exec from negatif, tam sayı değil ya da metin uzunluğundan büyükse RangeError fırlatır', () => {
  const p = new Pattern('a');
  for (const f of [-1, 1.5, 4, NaN]) expect(thrown(() => p.exec('abc', f))).toBeInstanceOf(RangeError);
});

it('exec from tam metin uzunluğuna eşitken kabul edilir ve sonda boş eşleşme döndürür', () => {
  const m = new Pattern('$').exec('abc', 3);
  expect(m?.index).toBe(3);
  expect(m?.end).toBe(3);
});

it('findAll üst üste binmeyen eşleşmeleri soldan sağa döndürür', () => {
  const ms = new Pattern(B + 'd+').findAll('a1b22');
  expect(ms.map((m) => m.text)).toEqual(['1', '22']);
  expect(ms.map((m) => m.index)).toEqual([1, 3]);
});

it('findAll boş eşleşmeden sonra bir karakter ilerler; a* için baa metninde konumlar 0-0, 1-3, 3-3 olur', () => {
  expect(new Pattern('a*').findAll('baa').map((m) => [m.index, m.end])).toEqual([[0, 0], [1, 3], [3, 3]]);
});

it('findAll önceki eşleşmenin bittiği yerdeki boş eşleşmeyi sayar; a* için aab metninde 0-2, 2-2, 3-3 olur', () => {
  expect(new Pattern('a*').findAll('aab').map((m) => [m.index, m.end])).toEqual([[0, 2], [2, 2], [3, 3]]);
});

it('Boş desen ab metninde üç boş eşleşme verir (konum 0, 1 ve 2)', () => {
  expect(new Pattern('').findAll('ab').map((m) => m.index)).toEqual([0, 1, 2]);
});

it('replace her findAll eşleşmesini metin şablonuyla değiştirir', () => {
  expect(new Pattern(B + 'd').replace('a1b2', '#')).toBe('a#b#');
});

it('replace metin şablonunu expand kurallarıyla genişletir ($&, $1, $$, $<ad>)', () => {
  expect(new Pattern(B + 'd').replace('a1b2', '<$&>')).toBe('a<1>b<2>');
  expect(new Pattern('(' + B + 'd)').replace('a1', '[$1$$]')).toBe('a[1$]');
  expect(new Pattern('(?<d>' + B + 'd)').replace('a1', '<$<d>>')).toBe('a<1>');
});

it('replace fonksiyonun döndürdüğü metni $ genişletmeden olduğu gibi ekler', () => {
  expect(new Pattern(B + 'd').replace('a1', (m) => '[' + m.text + '$1]')).toBe('a[1$1]');
});

it('replace fonksiyona eşleşme nesnesini verir; eşleşme konumları 1, 3, 4 ve sonuç ab olur', () => {
  const seen: number[] = [];
  const out = new Pattern(B + 'd').replace('a1b22', (m) => {
    seen.push(m.index);
    return '';
  });
  expect(seen).toEqual([1, 3, 4]);
  expect(out).toBe('ab');
});

it('replace boş eşleşmelerde de çalışır: x* deseni ab metninde -a-b- üretir', () => {
  expect(new Pattern('x*').replace('ab', '-')).toBe('-a-b-');
});

it('replace şablonundaki geçersiz $ kodu yalnız eşleşme genişletilirken PatternError fırlatır; eşleşme yoksa hata yoktur', () => {
  expect(thrown(() => new Pattern('a').replace('a', '$2'))).toBeInstanceOf(PatternError);
  expect(new Pattern('x').replace('abc', '$9')).toBe('abc');
});

it('Atomlara (^, $, kelime sınırı) niceleyici uygulanırsa PatternError fırlatır', () => {
  for (const src of ['^*', '$+', B + 'b+', B + 'B?', '^{2}']) {
    expect(thrown(() => new Pattern(src))).toBeInstanceOf(PatternError);
  }
});

it('split findAll eşleşmeleri arasındaki parçaları döndürür', () => {
  expect(new Pattern(',' + B + 's*').split('a, b,c')).toEqual(['a', 'b', 'c']);
});

it('split yakalanan grupların değerlerini parçalara eklemez', () => {
  expect(new Pattern('(-)').split('a-b')).toEqual(['a', 'b']);
});

it('split boş eşleşmelerle bölmez; eşleşme yoksa metnin tamamını tek parça olarak döndürür', () => {
  expect(new Pattern('x*').split('ab')).toEqual(['ab']);
  expect(new Pattern(',').split('')).toEqual(['']);
});

it('split baştaki ayırıcıdan sonra boş ilk parça üretir: virgül ile ,a metni boş metin ve a parçalarına ayrılır', () => {
  expect(new Pattern(',').split(',a')).toEqual(['', 'a']);
});
