import { describe, it, expect } from 'vitest';
import { tokenize, SyntaxFault } from './fn_lexer';
import { parse } from './fn_parser';
import { typeOf, TypeFault } from './fn_types';
import { evaluate, format, RunFault } from './fn_eval';
import { run } from './fn_run';

const NL = String.fromCharCode(10);
const Q = String.fromCharCode(34);
const B = String.fromCharCode(92);
const qs = (s: string): string => Q + s + Q;

function caught(f: () => unknown): unknown {
  try {
    f();
  } catch (e) {
    return e;
  }
  return undefined;
}
const val = (src: string): string => run(src).value;
const typ = (src: string): string => typeOf(parse(src));

describe('sozcuk cozumleme (fn_lexer)', () => {
  it('tokenize, isimlerin ve sayıların metnini kaynak sırasıyla verir', () => {
    expect(tokenize('abc 12').slice(0, 2).map((t) => t.text)).toEqual(['abc', '12']);
  });
  it('tokenize, işleçleri (+, *, ++, ::) kendi metinleriyle verir', () => {
    expect(tokenize('1 + 2 * 3').slice(0, 5).map((t) => t.text)).toEqual(['1', '+', '2', '*', '3']);
    expect(tokenize('a ++ b :: c').slice(0, 5).map((t) => t.text)).toEqual(['a', '++', 'b', '::', 'c']);
  });
  it('kaynağın ilk token satır 1 ve sütun 1 konumundadır', () => {
    const t = tokenize('x');
    expect(t[0].line).toBe(1);
    expect(t[0].column).toBe(1);
  });
  it('yeni satırdan sonraki token satır 2 ve sütun 3 alır, satır ve sütun 1den sayılır', () => {
    const tok = tokenize('ab' + NL + '  cd').find((t) => t.text === 'cd');
    expect(tok?.line).toBe(2);
    expect(tok?.column).toBe(3);
  });
  it('# yorumu satır sonuna kadar sürer ve atlanır', () => {
    expect(tokenize('1 # yorum' + NL + '2').map((t) => t.text).slice(0, 2)).toEqual(['1', '2']);
    expect(tokenize('1 # c' + NL + '2')[1].line).toBe(2);
  });
  it('tanınmayan bir karakter tokenize içinde SyntaxFault fırlatır', () => {
    expect(() => tokenize('1 ? 2')).toThrow(SyntaxFault);
  });
  it('tanınmayan karakterin SyntaxFault hatası satır 2 ve sütun 3 bilgisini taşır', () => {
    const e = caught(() => tokenize('let x = 1' + NL + '  @'));
    expect(e).toBeInstanceOf(SyntaxFault);
    expect((e as SyntaxFault).line).toBe(2);
    expect((e as SyntaxFault).column).toBe(3);
  });
  it('kapanmamış metin SyntaxFault fırlatır', () => {
    expect(() => tokenize(Q + 'abc')).toThrow(SyntaxFault);
  });
  it('kapanmamış metnin SyntaxFault hatası metnin açıldığı satır ve sütunu taşır', () => {
    const e = caught(() => tokenize('x' + NL + Q + 'ab'));
    expect(e).toBeInstanceOf(SyntaxFault);
    expect((e as SyntaxFault).line).toBe(2);
    expect((e as SyntaxFault).column).toBe(1);
  });
});

describe('soz dizimi (fn_parser)', () => {
  it('boş program SyntaxFault fırlatır', () => {
    expect(() => parse('')).toThrow(SyntaxFault);
  });
  it('sonunda işleç bulunan program SyntaxFault fırlatır: 1 +', () => {
    expect(() => parse('1 +')).toThrow(SyntaxFault);
  });
  it('a < b < c SyntaxFault fırlatır', () => {
    expect(() => parse('1 < 2 < 3')).toThrow(SyntaxFault);
  });
  it('kapanmayan parantez SyntaxFault fırlatır: (1 + 2', () => {
    expect(() => parse('(1 + 2')).toThrow(SyntaxFault);
  });
  it('tam ifadeden sonra artan girdi SyntaxFault fırlatır: 1 )', () => {
    expect(() => parse('1 )')).toThrow(SyntaxFault);
  });
  it('in anahtar sözcüğü olmayan let SyntaxFault fırlatır', () => {
    expect(() => parse('let x = 1 x')).toThrow(SyntaxFault);
  });
  it('yan yana iki değer uygulama sayılır: 1 2 bir SyntaxFault değil TypeFault verir', () => {
    const e = caught(() => typ('1 2'));
    expect(e).toBeInstanceOf(TypeFault);
    expect(e).not.toBeInstanceOf(SyntaxFault);
  });
});

describe('oncelik ve calistirma', () => {
  it('* + den sıkıdır: 1 + 2 * 3 değeri 7', () => {
    expect(val('1 + 2 * 3')).toBe('7');
  });
  it('- soldan birleşir: 7 - 2 - 1 değeri 4', () => {
    expect(val('7 - 2 - 1')).toBe('4');
  });
  it('/ ve * aynı seviyededir ve soldan birleşir: 10 / 3 * 3 değeri 9', () => {
    expect(val('10 / 3 * 3')).toBe('9');
  });
  it('&& , || den sıkıdır: false && true || true değeri true', () => {
    expect(val('false && true || true')).toBe('true');
  });
  it('== , && den sıkıdır: 1 == 1 && 2 < 3 değeri true', () => {
    expect(val('1 == 1 && 2 < 3')).toBe('true');
  });
  it(':: , + dan gevşektir: 1 + 1 :: [3] değeri [2, 3] ve türü List Int', () => {
    expect(run('1 + 1 :: [3]')).toEqual({ type: 'List Int', value: '[2, 3]' });
  });
  it(':: sağdan birleşir: 1 :: 2 :: [] değeri [1, 2]', () => {
    expect(val('1 :: 2 :: []')).toBe('[1, 2]');
  });
  it('uygulama + dan sıkıdır: head [5, 6] + 1 değeri 6', () => {
    expect(val('head [5, 6] + 1')).toBe('6');
  });
  it('uygulama soldan birleşir: let f = fn a => fn b => a - b in f 10 3 değeri 7', () => {
    expect(val('let f = fn a => fn b => a - b in f 10 3')).toBe('7');
  });
  it('iki ++ işleci ve show uygulaması doğru birleşir: metin ++ show 1 ++ metin, sonuç a1b', () => {
    expect(val(qs('a') + ' ++ show 1 ++ ' + qs('b'))).toBe(qs('a1b'));
  });
  it('fn gövdesi mümkün olduğunca sağa uzanır: let f = fn x => x + 1 in f 2 değeri 3', () => {
    expect(val('let f = fn x => x + 1 in f 2')).toBe('3');
  });
  it('let gövdesi sağa uzanır: let x = 1 in x + 1 değeri 2', () => {
    expect(val('let x = 1 in x + 1')).toBe('2');
  });
  it('if else dalı sağa uzanır: if false then 1 else 2 + 3 değeri 5', () => {
    expect(val('if false then 1 else 2 + 3')).toBe('5');
  });
  it('parantez ifadeyi gruplar: (1 + 2) * 3 değeri 9', () => {
    expect(val('(1 + 2) * 3')).toBe('9');
  });
  it('metnin içindeki # yorum değildir ve metnin parçasıdır', () => {
    expect(val(qs('a#b'))).toBe(qs('a#b'));
  });
  it('ad _ ile başlayabilir ve rakam içerebilir: let _a1 = 2 in _a1 * 3 değeri 6', () => {
    expect(val('let _a1 = 2 in _a1 * 3')).toBe('6');
  });
  it('run yorum içeren programı doğru çalıştırır: satır sonuna kadar süren yorumdan sonra 1 + 2 değeri 3', () => {
    expect(run('1 # yorum' + NL + '+ 2').value).toBe('3');
  });
});

describe('tur (fn_types)', () => {
  it('typeOf, 42 programının türü olarak Int verir', () => {
    expect(typeOf(parse('42'))).toBe('Int');
  });
  it('sayı Int, true ve false Bool, metin String türündedir', () => {
    expect(typ('42')).toBe('Int');
    expect(typ('true')).toBe('Bool');
    expect(typ('false')).toBe('Bool');
    expect(typ(qs('s'))).toBe('String');
  });
  it('liste [1, 2] türü List Int, boş liste [] türü List a', () => {
    expect(typ('[1, 2]')).toBe('List Int');
    expect(typ('[]')).toBe('List a');
  });
  it('fn x => x + 1 türü Int -> Int', () => {
    expect(typ('fn x => x + 1')).toBe('Int -> Int');
  });
  it('parametresi fonksiyon olan fn parantezli yazılır: fn f => f (f 1) türü (Int -> Int) -> Int', () => {
    expect(typ('fn f => f (f 1)')).toBe('(Int -> Int) -> Int');
  });
  it('iç içe liste parantezle yazılır: [[1], []] türü List (List Int)', () => {
    expect(typ('[[1], []]')).toBe('List (List Int)');
  });
  it('fonksiyon listesi parantezle yazılır: [fn x => x + 1] türü List (Int -> Int)', () => {
    expect(typ('[fn x => x + 1]')).toBe('List (Int -> Int)');
  });
  it('kimlik fn x => x türü a -> a', () => {
    expect(typ('fn x => x')).toBe('a -> a');
  });
  it('tür değişkenleri soldan sağa ilk görünme sırasıyla adlanır: fn y => fn x => x türü a -> b -> b', () => {
    expect(typ('fn y => fn x => x')).toBe('a -> b -> b');
  });
  it('fn x => fn y => x türü a -> b -> a', () => {
    expect(typ('fn x => fn y => x')).toBe('a -> b -> a');
  });
  it('derinlemesine tekrar eden değişken ilk göründüğü sırayla adlanır: fn f => fn x => f (f x) türü (a -> a) -> a -> a', () => {
    expect(typ('fn f => fn x => f (f x)')).toBe('(a -> a) -> a -> a');
  });
  it('let ile bağlı ad farklı kullanımlarda farklı türde olabilir: let id = fn x => x in if id true then id 1 else 2 türü Int', () => {
    expect(typ('let id = fn x => x in if id true then id 1 else 2')).toBe('Int');
  });
  it('dış fn parametresinin türü genelleştirilmez: fn f => let g = fn y => f y in if g true then g 1 == 1 else false TypeFault verir', () => {
    expect(() => typ('fn f => let g = fn y => f y in if g true then g 1 == 1 else false')).toThrow(TypeFault);
  });
  it('typeOf, uyuşmayan işlenenler için TypeFault verir: 1 + true', () => {
    expect(() => typeOf(parse('1 + true'))).toThrow(TypeFault);
  });
  it('koşulu Bool olmayan if TypeFault verir: if 1 then 2 else 3', () => {
    expect(() => typ('if 1 then 2 else 3')).toThrow(TypeFault);
  });
  it('dalları farklı türde olan if TypeFault verir: if true then 1 else metin', () => {
    expect(() => typ('if true then 1 else ' + qs('a'))).toThrow(TypeFault);
  });
  it('sonsuz tür fn x => x x TypeFault verir', () => {
    expect(() => typ('fn x => x x')).toThrow(TypeFault);
  });
  it('tanımsız ad TypeFault verir: y + 1', () => {
    expect(() => typ('y + 1')).toThrow(TypeFault);
  });
  it('iki fonksiyon arasında == TypeFault verir: (fn x => x) == (fn x => x)', () => {
    expect(() => typ('(fn x => x) == (fn x => x)')).toThrow(TypeFault);
  });
  it('fonksiyon listeleri arasında == TypeFault verir: [fn x => x] == []', () => {
    expect(() => typ('[fn x => x] == []')).toThrow(TypeFault);
  });
  it('tamsayılar arasında == türü Bool: 1 == 2 Bool', () => {
    expect(typ('1 == 2')).toBe('Bool');
  });
  it('tür değişkeni üzerinde == kabul edilir: fn x => x == x türü a -> Bool', () => {
    expect(typ('fn x => x == x')).toBe('a -> Bool');
  });
  it('Bool üzerinde < TypeFault verir: true < 1', () => {
    expect(() => typ('true < 1')).toThrow(TypeFault);
  });
  it('tamsayı üzerinde ++ TypeFault verir: 1 ++ 2', () => {
    expect(() => typ('1 ++ 2')).toThrow(TypeFault);
  });
  it('elemanı farklı türde olan :: TypeFault verir: 1 :: [true]', () => {
    expect(() => typ('1 :: [true]')).toThrow(TypeFault);
  });
  it('length metne uygulanınca TypeFault verir', () => {
    expect(() => typ('length ' + qs('abc'))).toThrow(TypeFault);
  });
  it('hazır fonksiyonların türleri: head [1] Int, tail [1, 2] List Int, isEmpty [] Bool, length [1] Int, show 1 String', () => {
    expect(typ('head [1]')).toBe('Int');
    expect(typ('tail [1, 2]')).toBe('List Int');
    expect(typ('isEmpty []')).toBe('Bool');
    expect(typ('length [1]')).toBe('Int');
    expect(typ('show 1')).toBe('String');
  });
});

describe('degerlendirme (fn_eval ve fn_run)', () => {
  it('tam sayı 42 olarak, 0 - 5 ise -5 olarak biçimlenir', () => {
    expect(val('42')).toBe('42');
    expect(val('0 - 5')).toBe('-5');
  });
  it('metindeki çift tırnak, önüne ters eğik çizgi konarak biçimlenir', () => {
    const src = Q + 'a' + B + Q + 'b' + Q;
    expect(run(src).value).toBe(src);
  });
  it('metindeki yeni satır kaçışı ve ters eğik çizgi kaçışı kaynak yazımıyla aynı biçimde gösterilir', () => {
    const srcN = Q + 'a' + B + 'n' + 'b' + Q;
    expect(run(srcN).value).toBe(srcN);
    const srcB = Q + 'a' + B + B + 'b' + Q;
    expect(run(srcB).value).toBe(srcB);
  });
  it('true ve false Bool değerleridir: 1 < 2 true, 2 == 3 false', () => {
    expect(val('1 < 2')).toBe('true');
    expect(val('2 == 3')).toBe('false');
  });
  it('/ sıfıra doğru keser: 7 / 2 değeri 3, (0 - 7) / 2 değeri -3', () => {
    expect(val('7 / 2')).toBe('3');
    expect(val('(0 - 7) / 2')).toBe('-3');
  });
  it('sıfıra bölme RunFault fırlatır', () => {
    expect(() => run('1 / 0')).toThrow(RunFault);
  });
  it('boş listede head RunFault fırlatır', () => {
    expect(() => run('head []')).toThrow(RunFault);
  });
  it('boş listede tail RunFault fırlatır', () => {
    expect(() => run('tail []')).toThrow(RunFault);
  });
  it('head ilk elemanı, tail kalanı, isEmpty boşluğu, length sayıyı verir', () => {
    expect(val('head [1, 2]')).toBe('1');
    expect(val('tail [1, 2, 3]')).toBe('[2, 3]');
    expect(val('isEmpty []')).toBe('true');
    expect(val('isEmpty [1]')).toBe('false');
    expect(val('length [1, 2, 3]')).toBe('3');
  });
  it('show tam sayıyı metne çevirir: show 42 sonucu 42 metnidir, show (0 - 5) sonucu -5 metnidir', () => {
    expect(val('show 42')).toBe(qs('42'));
    expect(val('show (0 - 5)')).toBe(qs('-5'));
  });
  it(':: listenin başına eleman ekler: 1 :: [2, 3] değeri [1, 2, 3], 0 :: [] değeri [0]', () => {
    expect(val('1 :: [2, 3]')).toBe('[1, 2, 3]');
    expect(val('0 :: []')).toBe('[0]');
  });
  it('listeler elemanları eşitse eşittir: [1, 2] == [1, 2] true, [1] == [2] false', () => {
    expect(val('[1, 2] == [1, 2]')).toBe('true');
    expect(val('[1] == [2]')).toBe('false');
  });
  it('iç içe listeler eleman eleman karşılaştırılır: [[1]] == [[1]] true', () => {
    expect(val('[[1]] == [[1]]')).toBe('true');
  });
  it('boş liste boş listeye eşittir: [] == [] true', () => {
    expect(val('[] == []')).toBe('true');
  });
  it('&& sol tarafı false ise sağ tarafı değerlendirmez', () => {
    expect(val('false && (1 / 0 == 0)')).toBe('false');
  });
  it('|| sol tarafı true ise sağ tarafı değerlendirmez', () => {
    expect(val('true || head [] == 1')).toBe('true');
  });
  it('&& sol tarafı true ise sağ tarafı değerlendirir ve sıfıra bölme RunFault verir', () => {
    expect(() => run('true && (1 / 0 == 0)')).toThrow(RunFault);
  });
  it('if yalnız seçilen dalı değerlendirir', () => {
    expect(val('if true then 1 else 1 / 0')).toBe('1');
  });
  it('liste elemanları isteklidir: [1 / 0] RunFault verir', () => {
    expect(() => run('[1 / 0]')).toThrow(RunFault);
  });
  it('let bağlanan değeri isteklidir: let x = 1 / 0 in 5 RunFault verir', () => {
    expect(() => run('let x = 1 / 0 in 5')).toThrow(RunFault);
  });
  it('fonksiyon argümanı isteklidir: (fn x => 5) (1 / 0) RunFault verir', () => {
    expect(() => run('(fn x => 5) (1 / 0)')).toThrow(RunFault);
  });
  it('let ile bağlı kimlik Int ve Bool için kullanılır: sonuç 1', () => {
    expect(val('let id = fn x => x in if id true then id 1 else 2')).toBe('1');
  });
  it('içteki let dıştaki bağlamayı gölgeler: let x = 1 in let x = 2 in x değeri 2', () => {
    expect(val('let x = 1 in let x = 2 in x')).toBe('2');
  });
  it('fonksiyon değeri <fn> olarak, fonksiyon listesi [<fn>] olarak biçimlenir', () => {
    expect(run('fn x => x').value).toBe('<fn>');
    expect(run('[fn x => x]').value).toBe('[<fn>]');
  });
  it('evaluate ve format: 1 + 2 değeri 3, [1, 2] değeri [1, 2], [] değeri []', () => {
    expect(format(evaluate(parse('1 + 2')))).toBe('3');
    expect(format(evaluate(parse('[1, 2]')))).toBe('[1, 2]');
    expect(format(evaluate(parse('[]')))).toBe('[]');
  });
  it('let rec ile 5 faktöriyel 120 eder', () => {
    expect(val('let rec fact = fn n => if n == 0 then 1 else n * fact (n - 1) in fact 5')).toBe('120');
  });
  it('let rec liste üzerinde özyinelemeyle [1, 2, 3] toplamını 6 verir', () => {
    expect(val('let rec sum = fn xs => if isEmpty xs then 0 else head xs + sum (tail xs) in sum [1, 2, 3]')).toBe('6');
  });
  it('let rec 10000 seviye derinlikte (kuyruk çağrısı olmayan) 1..10000 toplamını 50005000 olarak verir', () => {
    expect(val('let rec s = fn n => if n < 1 then 0 else n + s (n - 1) in s 10000')).toBe('50005000');
  });
  it('let rec 10000 seviye derinlikte 10000 değerini verir', () => {
    expect(val('let rec f = fn n => if n == 0 then 0 else 1 + f (n - 1) in f 10000')).toBe('10000');
  });
  it('maxSteps 4 iken üç seviyeli geri sayım çalışır ve 0 verir', () => {
    const CD = 'let rec f = fn n => if n == 0 then 0 else f (n - 1) in f 3';
    expect(run(CD, 4).value).toBe('0');
  });
  it('maxSteps 3 iken aynı program RunFault verir, dördüncü uygulama sınırı aşar', () => {
    const CD = 'let rec f = fn n => if n == 0 then 0 else f (n - 1) in f 3';
    expect(() => run(CD, 3)).toThrow(RunFault);
  });
  it('varsayılan maxSteps 1000000 iken 1000001 uygulamalı program RunFault verir', () => {
    const big = 'let rec f = fn n => if n == 0 then 0 else f (n - 1) in f 1000000';
    expect(() => run(big)).toThrow(RunFault);
  });
  it('hazır fonksiyon çağrıları maxSteps a sayılmaz: maxSteps 0 iken length [1, 2, 3] sonucu 3 ve head [1, 2] + length [1] sonucu 2', () => {
    expect(run('length [1, 2, 3]', 0).value).toBe('3');
    expect(run('head [1, 2] + length [1]', 0).value).toBe('2');
  });
  it('kullanıcı fonksiyonu uygulaması maxSteps 0 ile RunFault verir: (fn x => x) 1', () => {
    expect(() => run('(fn x => x) 1', 0)).toThrow(RunFault);
  });
  it('run tür ve biçimlendirilmiş değeri verir: 1 + 2 için Int ve 3', () => {
    expect(run('1 + 2')).toEqual({ type: 'Int', value: '3' });
  });
  it('run bir metin programında String türünü ve tırnaklı sonucu verir', () => {
    expect(run(qs('x') + ' ++ ' + qs('y'))).toEqual({ type: 'String', value: qs('xy') });
  });
  it('tür hatası varsa run hiç çalıştırmaz: (1 / 0) + true TypeFault verir, RunFault değil', () => {
    const e = caught(() => run('(1 / 0) + true'));
    expect(e).toBeInstanceOf(TypeFault);
    expect(e).not.toBeInstanceOf(RunFault);
  });
  it('run içinde söz dizimi hatası SyntaxFault verir: let x = in x', () => {
    expect(() => run('let x = in x')).toThrow(SyntaxFault);
  });
  it('run içinde tanımsız ad TypeFault verir: x', () => {
    expect(() => run('x')).toThrow(TypeFault);
  });
  it('run ile let bağlı kimlik Bool ve String için kullanılır ve String türü verir', () => {
    const r = run('let id = fn x => x in if id true then id ' + qs('a') + ' else ' + qs('b'));
    expect(r).toEqual({ type: 'String', value: qs('a') });
  });
  it('run fn x => x için a -> a türünü ve <fn> değerini verir', () => {
    expect(run('fn x => x')).toEqual({ type: 'a -> a', value: '<fn>' });
  });
});
