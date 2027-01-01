import { describe, it, expect } from 'vitest';
import { AliasService, NotFoundError } from './alias_service';
import { handle } from './alias_api';

describe('servis', () => {
  it('http:// ile başlayan adres ve kod verilmezse ilk kod lnk1 döner', () => {
    const s = new AliasService();
    expect(s.shorten('http://a.example')).toBe('lnk1');
  });

  it('https:// adresi ve verilen geçerli kod verilirse o kod aynen döner', () => {
    const s = new AliasService();
    expect(s.shorten('https://b.example', 'abc')).toBe('abc');
  });

  it('http:// veya https:// ile başlamayan adres RangeError fırlatır', () => {
    const s = new AliasService();
    expect(() => s.shorten('ftp://a.example')).toThrow(RangeError);
    expect(() => s.shorten('a.example')).toThrow(RangeError);
  });

  it('kod 2 karakterse RangeError fırlatır', () => {
    const s = new AliasService();
    expect(() => s.shorten('https://a.example', 'ab')).toThrow(RangeError);
  });

  it('kod 3 karakterse kabul edilir', () => {
    const s = new AliasService();
    expect(s.shorten('https://a.example', 'abc')).toBe('abc');
  });

  it('kod 12 karakterse kabul edilir', () => {
    const s = new AliasService();
    expect(s.shorten('https://a.example', 'abcdefghijkl')).toBe('abcdefghijkl');
  });

  it('kod 13 karakterse RangeError fırlatır', () => {
    const s = new AliasService();
    expect(() => s.shorten('https://a.example', 'abcdefghijklm')).toThrow(RangeError);
  });

  it('boş metin kodu verilirse (uzunluk 0) RangeError fırlatır ve kod üretilmez', () => {
    const s = new AliasService();
    expect(() => s.shorten('https://a.example', '')).toThrow(RangeError);
    expect(s.shorten('https://a.example')).toBe('lnk1');
  });

  it('büyük harf içeren kod RangeError fırlatır', () => {
    const s = new AliasService();
    expect(() => s.shorten('https://a.example', 'Abc')).toThrow(RangeError);
  });

  it('harf ve rakam dışında karakter (tire) içeren kod RangeError fırlatır', () => {
    const s = new AliasService();
    expect(() => s.shorten('https://a.example', 'ab-c')).toThrow(RangeError);
  });

  it('yalnız rakamlardan oluşan 3 karakterlik kod kabul edilir', () => {
    const s = new AliasService();
    expect(s.shorten('https://a.example', '000')).toBe('000');
  });

  it('kullanımdaki kod verilirse RangeError fırlatır', () => {
    const s = new AliasService();
    s.shorten('https://a.example', 'abc');
    expect(() => s.shorten('https://b.example', 'abc')).toThrow(RangeError);
  });

  it('kod verilmezse lnk1, lnk2, lnk3 sırasıyla üretilir', () => {
    const s = new AliasService();
    expect(s.shorten('https://a.example')).toBe('lnk1');
    expect(s.shorten('https://b.example')).toBe('lnk2');
    expect(s.shorten('https://c.example')).toBe('lnk3');
  });

  it('kod verilmezse kullanılmayan ilk lnkN üretilir', () => {
    const s = new AliasService();
    s.shorten('https://a.example', 'lnk2');
    expect(s.shorten('https://b.example')).toBe('lnk1');
    expect(s.shorten('https://c.example')).toBe('lnk3');
  });

  it('resolve adresi döndürür ve tıklanma sayısını 1 artırır', () => {
    const s = new AliasService();
    s.shorten('https://a.example', 'abc');
    expect(s.resolve('abc')).toBe('https://a.example');
    expect(s.hits('abc')).toBe(1);
  });

  it('bilinmeyen kodu resolve etmek NotFoundError fırlatır', () => {
    const s = new AliasService();
    expect(() => s.resolve('abc')).toThrow(NotFoundError);
  });

  it('yeni kodun tıklanma sayısı 0 döner', () => {
    const s = new AliasService();
    s.shorten('https://a.example', 'abc');
    expect(s.hits('abc')).toBe(0);
  });

  it('bilinmeyen kodun hits değeri NotFoundError fırlatır', () => {
    const s = new AliasService();
    expect(() => s.hits('abc')).toThrow(NotFoundError);
  });

  it('hits tıklanma sayısını değiştirmez', () => {
    const s = new AliasService();
    s.shorten('https://a.example', 'abc');
    expect(s.hits('abc')).toBe(0);
    expect(s.hits('abc')).toBe(0);
  });

  it('remove kodu siler; sonrasında resolve NotFoundError fırlatır', () => {
    const s = new AliasService();
    s.shorten('https://a.example', 'abc');
    s.remove('abc');
    expect(() => s.resolve('abc')).toThrow(NotFoundError);
  });

  it('bilinmeyen kodu remove etmek NotFoundError fırlatır', () => {
    const s = new AliasService();
    expect(() => s.remove('abc')).toThrow(NotFoundError);
  });
});

describe('HTTP arayüzü', () => {
  it('POST /links yalnız url ile 201 ve gövde { code: lnk1 } döner', () => {
    const s = new AliasService();
    const res = handle(s, { method: 'POST', path: '/links', body: { url: 'https://a.example' } });
    expect(res.status).toBe(201);
    expect(res.body).toEqual({ code: 'lnk1' });
  });

  it('POST /links verilen kodla 201 ve { code } döner; kod servis üzerinden çözülebilir', () => {
    const s = new AliasService();
    const res = handle(s, { method: 'POST', path: '/links', body: { url: 'https://a.example', code: 'abc' } });
    expect(res.status).toBe(201);
    expect(res.body).toEqual({ code: 'abc' });
    expect(s.resolve('abc')).toBe('https://a.example');
  });

  it('POST /links url eksikse 400 döner ve gövde yalnız string error alanı içerir', () => {
    const s = new AliasService();
    const res = handle(s, { method: 'POST', path: '/links', body: {} });
    expect(res.status).toBe(400);
    expect(Object.keys(res.body)).toEqual(['error']);
    expect(typeof res.body.error).toBe('string');
  });

  it('POST /links gövde yoksa 400 döner', () => {
    const s = new AliasService();
    const res = handle(s, { method: 'POST', path: '/links' });
    expect(res.status).toBe(400);
    expect(typeof res.body.error).toBe('string');
  });

  it('POST /links url metin değilse 400 döner', () => {
    const s = new AliasService();
    const res = handle(s, { method: 'POST', path: '/links', body: { url: 5 } });
    expect(res.status).toBe(400);
    expect(typeof res.body.error).toBe('string');
  });

  it('POST /links code metin değilse 400 döner', () => {
    const s = new AliasService();
    const res = handle(s, { method: 'POST', path: '/links', body: { url: 'https://a.example', code: 5 } });
    expect(res.status).toBe(400);
    expect(typeof res.body.error).toBe('string');
  });

  it('POST /links geçersiz kodla (2 karakter) 400 döner', () => {
    const s = new AliasService();
    const res = handle(s, { method: 'POST', path: '/links', body: { url: 'https://a.example', code: 'ab' } });
    expect(res.status).toBe(400);
    expect(typeof res.body.error).toBe('string');
  });

  it('POST /links code boş metin ise 400 döner', () => {
    const s = new AliasService();
    const res = handle(s, { method: 'POST', path: '/links', body: { url: 'https://a.example', code: '' } });
    expect(res.status).toBe(400);
    expect(typeof res.body.error).toBe('string');
  });

  it('POST /links geçersiz adresle (ftp) 400 döner', () => {
    const s = new AliasService();
    const res = handle(s, { method: 'POST', path: '/links', body: { url: 'ftp://a.example' } });
    expect(res.status).toBe(400);
    expect(typeof res.body.error).toBe('string');
  });

  it('POST /links kullanımdaki kodla 400 döner', () => {
    const s = new AliasService();
    s.shorten('https://a.example', 'abc');
    const res = handle(s, { method: 'POST', path: '/links', body: { url: 'https://b.example', code: 'abc' } });
    expect(res.status).toBe(400);
    expect(typeof res.body.error).toBe('string');
  });

  it('GET /links/<code> 302 ve { location } döner ve tıklamayı sayar', () => {
    const s = new AliasService();
    s.shorten('https://a.example', 'abc');
    const res = handle(s, { method: 'GET', path: '/links/abc' });
    expect(res.status).toBe(302);
    expect(res.body).toEqual({ location: 'https://a.example' });
    expect(s.hits('abc')).toBe(1);
  });

  it('GET /links/<code> bilinmeyen kodda 404 döner ve error metni içerir', () => {
    const s = new AliasService();
    const res = handle(s, { method: 'GET', path: '/links/abc' });
    expect(res.status).toBe(404);
    expect(Object.keys(res.body)).toEqual(['error']);
    expect(typeof res.body.error).toBe('string');
  });

  it('GET /links/<code>/stats 200 ve { code, url, hits } döner; hits başlangıçta 0 olur', () => {
    const s = new AliasService();
    s.shorten('https://a.example', 'abc');
    const res = handle(s, { method: 'GET', path: '/links/abc/stats' });
    expect(res.status).toBe(200);
    expect(res.body).toEqual({ code: 'abc', url: 'https://a.example', hits: 0 });
  });

  it('GET /links/<code>/stats tıklanma sayısını artırmaz', () => {
    const s = new AliasService();
    s.shorten('https://a.example', 'abc');
    handle(s, { method: 'GET', path: '/links/abc/stats' });
    const res = handle(s, { method: 'GET', path: '/links/abc/stats' });
    expect(res.body).toEqual({ code: 'abc', url: 'https://a.example', hits: 0 });
    expect(s.hits('abc')).toBe(0);
  });

  it('GET /links/<code>/stats bilinmeyen kodda 404 döner', () => {
    const s = new AliasService();
    const res = handle(s, { method: 'GET', path: '/links/abc/stats' });
    expect(res.status).toBe(404);
    expect(typeof res.body.error).toBe('string');
  });

  it('DELETE /links/<code> 200 ve { deleted: <kod> } döner ve bağlantıyı siler', () => {
    const s = new AliasService();
    s.shorten('https://a.example', 'abc');
    const res = handle(s, { method: 'DELETE', path: '/links/abc' });
    expect(res.status).toBe(200);
    expect(res.body).toEqual({ deleted: 'abc' });
    expect(handle(s, { method: 'GET', path: '/links/abc' }).status).toBe(404);
  });

  it('DELETE /links/<code> bilinmeyen kodda 404 döner', () => {
    const s = new AliasService();
    const res = handle(s, { method: 'DELETE', path: '/links/abc' });
    expect(res.status).toBe(404);
    expect(typeof res.body.error).toBe('string');
  });

  it('PUT /links/<code> gibi diğer yöntemler 404 döner ve bağlantıyı değiştirmez', () => {
    const s = new AliasService();
    s.shorten('https://a.example', 'abc');
    const res = handle(s, { method: 'PUT', path: '/links/abc' });
    expect(res.status).toBe(404);
    expect(typeof res.body.error).toBe('string');
    expect(s.hits('abc')).toBe(0);
  });

  it('GET /health gibi bilinmeyen yollar 404 döner', () => {
    const s = new AliasService();
    const res = handle(s, { method: 'GET', path: '/health' });
    expect(res.status).toBe(404);
    expect(typeof res.body.error).toBe('string');
  });

  it('GET /links/ (kod yok) 404 döner', () => {
    const s = new AliasService();
    const res = handle(s, { method: 'GET', path: '/links/' });
    expect(res.status).toBe(404);
    expect(typeof res.body.error).toBe('string');
  });

  it('GET /links/<code>/ sondaki eğik çizgiyle 404 döner ve tıklamayı saymaz', () => {
    const s = new AliasService();
    s.shorten('https://a.example', 'abc');
    const res = handle(s, { method: 'GET', path: '/links/abc/' });
    expect(res.status).toBe(404);
    expect(typeof res.body.error).toBe('string');
    expect(s.hits('abc')).toBe(0);
  });

  it('GET /links/a/b gibi fazla segmentli yol 404 döner', () => {
    const s = new AliasService();
    s.shorten('https://a.example', 'abc');
    const res = handle(s, { method: 'GET', path: '/links/abc/x/y' });
    expect(res.status).toBe(404);
    expect(typeof res.body.error).toBe('string');
  });

  it('POST /links/<code> 404 döner', () => {
    const s = new AliasService();
    s.shorten('https://a.example', 'abc');
    const res = handle(s, { method: 'POST', path: '/links/abc' });
    expect(res.status).toBe(404);
    expect(typeof res.body.error).toBe('string');
  });

  it('her hata yanıtının gövdesi yalnız string error alanı içerir', () => {
    const s = new AliasService();
    const errors = [
      handle(s, { method: 'POST', path: '/links', body: {} }),
      handle(s, { method: 'GET', path: '/links/zzz' }),
      handle(s, { method: 'DELETE', path: '/links/zzz' }),
      handle(s, { method: 'PUT', path: '/other' }),
    ];
    for (const res of errors) {
      expect(res.status).toBeGreaterThanOrEqual(400);
      expect(Object.keys(res.body)).toEqual(['error']);
      expect(typeof res.body.error).toBe('string');
    }
  });
});

describe('yönlendirme', () => {
  it('retarget bir kodun adresini değiştirir; sonrasında resolve yeni adresi döndürür', () => {
    const s = new AliasService();
    s.shorten('https://a.example', 'abc');
    s.retarget('abc', 'https://b.example');
    expect(s.resolve('abc')).toBe('https://b.example');
    expect(s.target('abc')).toBe('https://b.example');
  });

  it('retarget https:// ile başlayan adresi de http:// ile başlayan adresi de kabul eder', () => {
    const s = new AliasService();
    s.shorten('https://a.example', 'abc');
    s.retarget('abc', 'http://b.example');
    expect(s.target('abc')).toBe('http://b.example');
    s.retarget('abc', 'https://c.example');
    expect(s.target('abc')).toBe('https://c.example');
  });

  it('retarget bilinmeyen kodda NotFoundError fırlatır ve mevcut bir kodun adresini değiştirmez', () => {
    const s = new AliasService();
    expect(() => s.retarget('abc', 'https://b.example')).toThrow(NotFoundError);
    s.shorten('https://a.example', 'abc');
    expect(() => s.retarget('zzz', 'https://b.example')).toThrow(NotFoundError);
    expect(s.target('abc')).toBe('https://a.example');
    expect(s.hits('abc')).toBe(0);
  });

  it('retarget http:// veya https:// ile başlamayan adresle RangeError fırlatır ve adresi değiştirmez', () => {
    const s = new AliasService();
    s.shorten('https://a.example', 'abc');
    expect(() => s.retarget('abc', 'ftp://b.example')).toThrow(RangeError);
    expect(() => s.retarget('abc', 'b.example')).toThrow(RangeError);
    expect(s.target('abc')).toBe('https://a.example');
    expect(s.history('abc')).toEqual([]);
  });

  it('retarget sonrası kodun toplam tıklanma sayısı eski değerinden devam eder', () => {
    const s = new AliasService();
    s.shorten('https://a.example', 'abc');
    s.resolve('abc');
    s.resolve('abc');
    s.retarget('abc', 'https://b.example');
    expect(s.hits('abc')).toBe(2);
    s.resolve('abc');
    expect(s.hits('abc')).toBe(3);
  });

  it('history yönlendirilmemiş bir kod için boş dizi döner', () => {
    const s = new AliasService();
    s.shorten('https://a.example', 'abc');
    expect(s.history('abc')).toEqual([]);
  });

  it('history bilinmeyen kodda NotFoundError fırlatır', () => {
    const s = new AliasService();
    expect(() => s.history('abc')).toThrow(NotFoundError);
  });

  it('history her eski adresi, en eskisi önce olacak şekilde, o adresteyken yapılan açılış sayısıyla listeler', () => {
    const s = new AliasService();
    s.shorten('https://a.example', 'abc');
    s.resolve('abc');
    s.resolve('abc');
    s.retarget('abc', 'https://b.example');
    s.resolve('abc');
    s.retarget('abc', 'https://c.example');
    expect(s.history('abc')).toEqual([
      { url: 'https://a.example', hits: 2 },
      { url: 'https://b.example', hits: 1 },
    ]);
  });

  it('history güncel adresi içermez; güncel adresteki açılışlar listeye girmez', () => {
    const s = new AliasService();
    s.shorten('https://a.example', 'abc');
    s.resolve('abc');
    s.resolve('abc');
    s.retarget('abc', 'https://b.example');
    s.resolve('abc');
    s.retarget('abc', 'https://c.example');
    s.resolve('abc');
    s.resolve('abc');
    s.resolve('abc');
    expect(s.history('abc')).toEqual([
      { url: 'https://a.example', hits: 2 },
      { url: 'https://b.example', hits: 1 },
    ]);
  });

  it('her adresin açılış sayısı ayrıdır; eski adreslerin sayıları ile güncel adresin açılışları toplam hits değerini verir', () => {
    const s = new AliasService();
    s.shorten('https://a.example', 'abc');
    s.resolve('abc');
    s.resolve('abc');
    s.retarget('abc', 'https://b.example');
    s.resolve('abc');
    s.retarget('abc', 'https://c.example');
    s.resolve('abc');
    s.resolve('abc');
    s.resolve('abc');
    let sum = 0;
    for (const e of s.history('abc')) {
      sum += e.hits;
    }
    expect(s.hits('abc')).toBe(6);
    expect(sum + 3).toBe(6);
  });

  it('yönlendirme sonrası yeni adresin açılış sayacı 0 ile başlar', () => {
    const s = new AliasService();
    s.shorten('https://a.example', 'abc');
    s.resolve('abc');
    s.retarget('abc', 'https://b.example');
    expect(s.history('abc')).toEqual([{ url: 'https://a.example', hits: 1 }]);
    s.resolve('abc');
    s.retarget('abc', 'https://c.example');
    expect(s.history('abc')).toEqual([
      { url: 'https://a.example', hits: 1 },
      { url: 'https://b.example', hits: 1 },
    ]);
  });

  it('POST /links/<kod>/target 200 ve { code, url } döner ve adresi değiştirir', () => {
    const s = new AliasService();
    s.shorten('https://a.example', 'abc');
    const res = handle(s, { method: 'POST', path: '/links/abc/target', body: { url: 'https://b.example' } });
    expect(res.status).toBe(200);
    expect(res.body).toEqual({ code: 'abc', url: 'https://b.example' });
    expect(s.target('abc')).toBe('https://b.example');
  });

  it('POST /links/<kod>/target url eksikse veya metin değilse 400 döner ve gövde yalnız string error alanı içerir', () => {
    const s = new AliasService();
    s.shorten('https://a.example', 'abc');
    const missing = handle(s, { method: 'POST', path: '/links/abc/target', body: {} });
    expect(missing.status).toBe(400);
    expect(Object.keys(missing.body)).toEqual(['error']);
    expect(typeof missing.body.error).toBe('string');
    const notString = handle(s, { method: 'POST', path: '/links/abc/target', body: { url: 5 } });
    expect(notString.status).toBe(400);
    expect(Object.keys(notString.body)).toEqual(['error']);
    expect(typeof notString.body.error).toBe('string');
  });

  it('POST /links/<kod>/target bilinmeyen kodda 404 döner ve gövde yalnız string error alanı içerir', () => {
    const s = new AliasService();
    const res = handle(s, { method: 'POST', path: '/links/abc/target', body: { url: 'https://b.example' } });
    expect(res.status).toBe(404);
    expect(Object.keys(res.body)).toEqual(['error']);
    expect(typeof res.body.error).toBe('string');
  });

  it('POST /links/<kod>/target geçersiz adresle 400 döner ve adres değişmez', () => {
    const s = new AliasService();
    s.shorten('https://a.example', 'abc');
    const res = handle(s, { method: 'POST', path: '/links/abc/target', body: { url: 'ftp://b.example' } });
    expect(res.status).toBe(400);
    expect(typeof res.body.error).toBe('string');
    expect(s.target('abc')).toBe('https://a.example');
  });

  it('GET /links/<kod>/history 200 ve { code, history } döner; liste servis history sırasıyla aynıdır', () => {
    const s = new AliasService();
    s.shorten('https://a.example', 'abc');
    s.resolve('abc');
    s.retarget('abc', 'https://b.example');
    s.resolve('abc');
    s.retarget('abc', 'https://c.example');
    const res = handle(s, { method: 'GET', path: '/links/abc/history' });
    expect(res.status).toBe(200);
    expect(res.body).toEqual({
      code: 'abc',
      history: [
        { url: 'https://a.example', hits: 1 },
        { url: 'https://b.example', hits: 1 },
      ],
    });
  });

  it('GET /links/<kod>/history bilinmeyen kodda 404 döner ve gövde yalnız string error alanı içerir', () => {
    const s = new AliasService();
    const res = handle(s, { method: 'GET', path: '/links/abc/history' });
    expect(res.status).toBe(404);
    expect(Object.keys(res.body)).toEqual(['error']);
    expect(typeof res.body.error).toBe('string');
  });

  it('GET /links/<kod>/stats yönlendirmeden sonra yine yalnız { code, url, hits } döner', () => {
    const s = new AliasService();
    s.shorten('https://a.example', 'abc');
    s.resolve('abc');
    s.retarget('abc', 'https://b.example');
    const res = handle(s, { method: 'GET', path: '/links/abc/stats' });
    expect(res.status).toBe(200);
    expect(res.body).toEqual({ code: 'abc', url: 'https://b.example', hits: 1 });
  });
});
