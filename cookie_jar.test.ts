import { describe, it, expect } from 'vitest';
import { CookieError, parseSetCookie, CookieJar } from './cookie_jar';

describe('parseSetCookie', () => {
  it('ilk parça ad=değer olarak ayrılır; öznitelik alanları varsayılan değerlerdedir', () => {
    const c = parseSetCookie('sid=abc');
    expect(c.name).toBe('sid');
    expect(c.value).toBe('abc');
    expect(c.domain).toBeNull();
    expect(c.path).toBeNull();
    expect(c.maxAge).toBeNull();
    expect(c.secure).toBe(false);
    expect(c.httpOnly).toBe(false);
  });

  it('değer, ad=değer parçasında ilk = işaretinden sonrasıdır', () => {
    const c = parseSetCookie('a=b=c');
    expect(c.name).toBe('a');
    expect(c.value).toBe('b=c');
  });

  it('boş ad içeren ilk parça CookieError fırlatır', () => {
    expect(() => parseSetCookie('=x')).toThrow(CookieError);
    expect(() => parseSetCookie('   =x')).toThrow(CookieError);
  });

  it('= işareti olmayan ilk parça CookieError fırlatır', () => {
    expect(() => parseSetCookie('abc')).toThrow(CookieError);
  });

  it('parçalar kırpılır: boşluklu ad ve Secure bayrağı doğru okunur', () => {
    const c = parseSetCookie('  sid=1 ;  Secure  ');
    expect(c.name).toBe('sid');
    expect(c.value).toBe('1');
    expect(c.secure).toBe(true);
  });

  it('öznitelik adları büyük/küçük harf duyarsızdır', () => {
    const c = parseSetCookie('a=1; SECURE; httponly; DOMAIN=Example.com');
    expect(c.secure).toBe(true);
    expect(c.httpOnly).toBe(true);
    expect(c.domain).toBe('example.com');
  });

  it('Domain baştaki noktayı atar ve küçük harfe çevirir', () => {
    expect(parseSetCookie('a=1; Domain=.Example.COM').domain).toBe('example.com');
  });

  it('Domain yalnız nokta ise yok sayılır (domain null)', () => {
    expect(parseSetCookie('a=1; Domain=.').domain).toBeNull();
  });

  it('Domain boş değerliyse yok sayılır (domain null)', () => {
    expect(parseSetCookie('a=1; Domain=').domain).toBeNull();
  });

  it('Path / ile başlamıyorsa yok sayılır, / ile başlıyorsa değeri alınır', () => {
    expect(parseSetCookie('a=1; Path=shop').path).toBeNull();
    expect(parseSetCookie('a=1; Path=/shop').path).toBe('/shop');
  });

  it('Max-Age yalnız isteğe bağlı eksi ve rakamlardan oluşuyorsa sayıdır', () => {
    expect(parseSetCookie('a=1; Max-Age=60').maxAge).toBe(60);
    expect(parseSetCookie('a=1; Max-Age=-5').maxAge).toBe(-5);
    expect(parseSetCookie('a=1; Max-Age=0').maxAge).toBe(0);
  });

  it('Max-Age rakam içermiyorsa veya başka karakter içeriyorsa yok sayılır', () => {
    expect(parseSetCookie('a=1; Max-Age=').maxAge).toBeNull();
    expect(parseSetCookie('a=1; Max-Age=-').maxAge).toBeNull();
    expect(parseSetCookie('a=1; Max-Age=1a').maxAge).toBeNull();
    expect(parseSetCookie('a=1; Max-Age=1.5').maxAge).toBeNull();
  });

  it('bilinmeyen öznitelikler yok sayılır', () => {
    const c = parseSetCookie('a=1; Foo=bar; Baz');
    expect(c.name).toBe('a');
    expect(c.value).toBe('1');
    expect(c.domain).toBeNull();
    expect(c.path).toBeNull();
    expect(c.maxAge).toBeNull();
    expect(c.secure).toBe(false);
    expect(c.httpOnly).toBe(false);
  });
});

describe('CookieJar.setCookie', () => {
  it('setCookie geçersiz başlıkta CookieError fırlatır', () => {
    const jar = new CookieJar();
    expect(() => jar.setCookie('=x', 'h', '/', 0)).toThrow(CookieError);
  });

  it('Domain yoksa çerez yalnız tam bu host a gider', () => {
    const jar = new CookieJar();
    expect(jar.setCookie('a=1', 'example.com', '/', 0)).toBe(true);
    expect(jar.cookieHeader('example.com', '/', false, 0)).toBe('a=1');
    expect(jar.cookieHeader('sub.example.com', '/', false, 0)).toBe('');
  });

  it('Domain host alanına eşitse setCookie true döner ve çerez saklanır', () => {
    const jar = new CookieJar();
    expect(jar.setCookie('a=1; Domain=example.com', 'example.com', '/', 0)).toBe(true);
    expect(jar.cookieHeader('example.com', '/', false, 0)).toBe('a=1');
  });

  it('Domain ne alanın kendisi ne de alt alanı olmayan host için false döner ve hiçbir şey saklanmaz', () => {
    const jar = new CookieJar();
    expect(jar.setCookie('a=1; Domain=example.com', 'evil.com', '/', 0)).toBe(false);
    expect(jar.setCookie('a=1; Domain=example.com', 'notexample.com', '/', 0)).toBe(false);
    expect(jar.cookieHeader('evil.com', '/', false, 0)).toBe('');
    expect(jar.cookieHeader('notexample.com', '/', false, 0)).toBe('');
  });

  it('Domain çerezi alan adının alt alanlarına da gider', () => {
    const jar = new CookieJar();
    expect(jar.setCookie('a=1; Domain=example.com', 'www.example.com', '/', 0)).toBe(true);
    expect(jar.cookieHeader('example.com', '/', false, 0)).toBe('a=1');
    expect(jar.cookieHeader('www.example.com', '/', false, 0)).toBe('a=1');
    expect(jar.cookieHeader('deep.www.example.com', '/', false, 0)).toBe('a=1');
  });

  it('Domain çerezi example.com.evil.com gibi alan adına eşit olmayan hostlara gitmez', () => {
    const jar = new CookieJar();
    jar.setCookie('a=1; Domain=example.com', 'example.com', '/', 0);
    expect(jar.cookieHeader('example.com.evil.com', '/', false, 0)).toBe('');
  });

  it('aynı ad, alan ve yol üçlüsü değiştirilir: sonra yalnız yeni değer döner', () => {
    const jar = new CookieJar();
    jar.setCookie('a=1', 'h', '/', 0);
    jar.setCookie('a=2', 'h', '/', 0);
    expect(jar.cookieHeader('h', '/', false, 0)).toBe('a=2');
  });

  it('aynı ad farklı yolda ayrı çerez olarak saklanır', () => {
    const jar = new CookieJar();
    jar.setCookie('a=1', 'h', '/x/y', 0);
    jar.setCookie('a=2', 'h', '/', 0);
    expect(jar.cookieHeader('h', '/x/y', false, 0)).toBe('a=1; a=2');
  });

  it('değiştirilen çerez ilk oluşturulma sırasını korur', () => {
    const jar = new CookieJar();
    jar.setCookie('a=1', 'h', '/', 0);
    jar.setCookie('b=1', 'h', '/', 0);
    jar.setCookie('a=2', 'h', '/', 0);
    expect(jar.cookieHeader('h', '/', false, 0)).toBe('a=2; b=1');
  });

  it('Max-Age ≤ 0 eşleşen çerezi siler ve false döner (0 ve negatif)', () => {
    const jar = new CookieJar();
    jar.setCookie('a=1', 'h', '/', 0);
    jar.setCookie('b=1', 'h', '/', 0);
    expect(jar.setCookie('a=9; Max-Age=0', 'h', '/', 0)).toBe(false);
    expect(jar.setCookie('b=9; Max-Age=-1', 'h', '/', 0)).toBe(false);
    expect(jar.cookieHeader('h', '/', false, 0)).toBe('');
  });

  it('Max-Age > 0 ile setCookie true döner', () => {
    const jar = new CookieJar();
    expect(jar.setCookie('a=1; Max-Age=10', 'h', '/', 100)).toBe(true);
  });

  it('Max-Age > 0 çerez now+maxAge anında geçersiz olur; bir saniye önce hâlâ geçerlidir', () => {
    const jar = new CookieJar();
    jar.setCookie('a=1; Max-Age=10', 'h', '/', 100);
    expect(jar.cookieHeader('h', '/', false, 109)).toBe('a=1');
    expect(jar.cookieHeader('h', '/', false, 110)).toBe('');
  });

  it('Path yoksa varsayılan yol istek yolunun son / işaretinden öncesidir (/shop/cart için /shop)', () => {
    const jar = new CookieJar();
    jar.setCookie('sid=1', 'example.com', '/shop/cart', 0);
    expect(jar.cookieHeader('example.com', '/shop', false, 0)).toBe('sid=1');
    expect(jar.cookieHeader('example.com', '/shop/x', false, 0)).toBe('sid=1');
    expect(jar.cookieHeader('example.com', '/shopping', false, 0)).toBe('');
  });

  it('tek bölümlü istek yolunda (/cart) varsayılan yol /dur', () => {
    const jar = new CookieJar();
    jar.setCookie('a=1', 'h', '/cart', 0);
    expect(jar.cookieHeader('h', '/other', false, 0)).toBe('a=1');
  });

  it('/ ile başlamayan istek yolunda varsayılan yol /dur', () => {
    const jar = new CookieJar();
    jar.setCookie('a=1', 'h', 'cart/x', 0);
    expect(jar.cookieHeader('h', '/zzz', false, 0)).toBe('a=1');
  });

  it('Path niteliği varsa varsayılan yolun yerine kullanılır', () => {
    const jar = new CookieJar();
    jar.setCookie('a=1; Path=/x', 'h', '/shop/cart', 0);
    expect(jar.cookieHeader('h', '/x/y', false, 0)).toBe('a=1');
    expect(jar.cookieHeader('h', '/shop', false, 0)).toBe('');
  });

  it('Secure çerez yalnız secure=true isteklerde gider', () => {
    const jar = new CookieJar();
    jar.setCookie('a=1; Secure', 'h', '/', 0);
    expect(jar.cookieHeader('h', '/', false, 0)).toBe('');
    expect(jar.cookieHeader('h', '/', true, 0)).toBe('a=1');
  });

  it('Secure olmayan çerez secure=false istekte de gider', () => {
    const jar = new CookieJar();
    jar.setCookie('a=1', 'h', '/', 0);
    expect(jar.cookieHeader('h', '/', false, 0)).toBe('a=1');
  });
});

describe('CookieJar.cookieHeader', () => {
  it('cookieHeader birden fazla çerezi ad=değer olarak "; " ile birleştirir', () => {
    const jar = new CookieJar();
    jar.setCookie('a=1', 'h', '/', 0);
    jar.setCookie('b=2', 'h', '/', 0);
    expect(jar.cookieHeader('h', '/', false, 0)).toBe('a=1; b=2');
  });

  it('gönderilecek çerez yoksa cookieHeader boş string döner', () => {
    const jar = new CookieJar();
    expect(jar.cookieHeader('h', '/', false, 0)).toBe('');
  });

  it('Path=/a çerezi /ab isteğine gitmez, /a ve /a/b isteklerine gider', () => {
    const jar = new CookieJar();
    jar.setCookie('a=1; Path=/a', 'h', '/', 0);
    expect(jar.cookieHeader('h', '/ab', false, 0)).toBe('');
    expect(jar.cookieHeader('h', '/a', false, 0)).toBe('a=1');
    expect(jar.cookieHeader('h', '/a/b', false, 0)).toBe('a=1');
  });

  it('Path=/a/ çerezi /a/b isteğine gider, /ab isteğine gitmez', () => {
    const jar = new CookieJar();
    jar.setCookie('a=1; Path=/a/', 'h', '/', 0);
    expect(jar.cookieHeader('h', '/a/b', false, 0)).toBe('a=1');
    expect(jar.cookieHeader('h', '/ab', false, 0)).toBe('');
  });

  it('Path=/ çerezi her yola gider', () => {
    const jar = new CookieJar();
    jar.setCookie('a=1; Path=/', 'h', '/', 0);
    expect(jar.cookieHeader('h', '/anything/deep', false, 0)).toBe('a=1');
  });

  it('daha uzun yollu çerez önce gelir', () => {
    const jar = new CookieJar();
    jar.setCookie('a=1; Path=/x', 'h', '/', 0);
    jar.setCookie('bb=2; Path=/x/y', 'h', '/', 0);
    jar.setCookie('c=3; Path=/x', 'h', '/', 0);
    expect(jar.cookieHeader('h', '/x/y/z', false, 0)).toBe('bb=2; a=1; c=3');
  });

  it('eşit yol uzunluğunda önce oluşturulan çerez önce gelir', () => {
    const jar = new CookieJar();
    jar.setCookie('a=1; Path=/x', 'h', '/', 0);
    jar.setCookie('c=3; Path=/x', 'h', '/', 0);
    expect(jar.cookieHeader('h', '/x/y', false, 0)).toBe('a=1; c=3');
  });
});
