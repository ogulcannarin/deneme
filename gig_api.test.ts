import { describe, it, expect } from 'vitest';
import { GigService, NotFoundError } from './gig_service';
import { handle } from './gig_api';

describe('gig service', () => {
  it('NotFoundError, Error sınıfından türetilmiş dışa aktarılmış bir sınıftır', () => {
    const e = new NotFoundError('x');
    expect(e).toBeInstanceOf(Error);
    expect(e).toBeInstanceOf(NotFoundError);
  });

  it('createGig, 1den başlayıp her yeni konserde 1 artan kimlik döndürür', () => {
    const s = new GigService();
    expect(s.createGig('Rock', 2)).toBe(1);
    expect(s.createGig('Jazz', 2)).toBe(2);
    expect(s.createGig('Pop', 2)).toBe(3);
  });

  it('createGig, boş isimle RangeError fırlatır', () => {
    const s = new GigService();
    expect(() => s.createGig('', 2)).toThrow(RangeError);
  });

  it('createGig, yalnız boşluklardan oluşan isimle RangeError fırlatır', () => {
    const s = new GigService();
    expect(() => s.createGig('   ', 2)).toThrow(RangeError);
  });

  it('createGig, kapasite 0 ile RangeError fırlatır', () => {
    const s = new GigService();
    expect(() => s.createGig('Rock', 0)).toThrow(RangeError);
  });

  it('createGig, kapasite -1 ile RangeError fırlatır', () => {
    const s = new GigService();
    expect(() => s.createGig('Rock', -1)).toThrow(RangeError);
  });

  it('createGig, kapasite 1.5 ile RangeError fırlatır', () => {
    const s = new GigService();
    expect(() => s.createGig('Rock', 1.5)).toThrow(RangeError);
  });

  it('createGig, kapasite tam olarak 1 ise konser oluşturur', () => {
    const s = new GigService();
    expect(s.createGig('Tek', 1)).toBe(1);
    expect(s.info(1).capacity).toBe(1);
  });

  it('book, konser varken yer ve kayıt uygunsa kişiyi katılımcılara ekler', () => {
    const s = new GigService();
    const id = s.createGig('Rock', 2);
    s.book(id, 'Ali');
    expect(s.info(id).attendees).toEqual(['Ali']);
  });

  it('book, kapasite kadar kişi kabul eder ve kalan yer 0 olur', () => {
    const s = new GigService();
    const id = s.createGig('Rock', 2);
    s.book(id, 'Ali');
    s.book(id, 'Ayşe');
    expect(s.info(id).remaining).toBe(0);
  });

  it('book, konser yoksa NotFoundError fırlatır', () => {
    const s = new GigService();
    expect(() => s.book(9, 'Ali')).toThrow(NotFoundError);
  });

  it('book, boş kişi adıyla RangeError fırlatır', () => {
    const s = new GigService();
    const id = s.createGig('Rock', 2);
    expect(() => s.book(id, '')).toThrow(RangeError);
  });

  it('book, konser doluyken RangeError fırlatır', () => {
    const s = new GigService();
    const id = s.createGig('Rock', 1);
    s.book(id, 'Ali');
    expect(() => s.book(id, 'Ayşe')).toThrow(RangeError);
  });

  it('book, kişi zaten kayıtlıysa RangeError fırlatır', () => {
    const s = new GigService();
    const id = s.createGig('Rock', 3);
    s.book(id, 'Ali');
    expect(() => s.book(id, 'Ali')).toThrow(RangeError);
  });

  it('cancel, kişiyi katılımcılardan çıkarır ve sonra aynı kişi yeniden kaydedilebilir', () => {
    const s = new GigService();
    const id = s.createGig('Rock', 2);
    s.book(id, 'Ali');
    s.cancel(id, 'Ali');
    expect(s.info(id).attendees).toEqual([]);
    expect(s.info(id).remaining).toBe(2);
    s.book(id, 'Ali');
    expect(s.info(id).attendees).toEqual(['Ali']);
  });

  it('cancel, konser yoksa NotFoundError fırlatır', () => {
    const s = new GigService();
    expect(() => s.cancel(9, 'Ali')).toThrow(NotFoundError);
  });

  it('cancel, kişi kayıtlı değilse RangeError fırlatır', () => {
    const s = new GigService();
    const id = s.createGig('Rock', 2);
    expect(() => s.cancel(id, 'Ali')).toThrow(RangeError);
  });

  it('info, ad, kapasite, kalan yer ve katılımcıları kayıt sırasıyla döndürür', () => {
    const s = new GigService();
    const id = s.createGig('Rock', 3);
    s.book(id, 'Ayşe');
    s.book(id, 'Ali');
    expect(s.info(id)).toEqual({ name: 'Rock', capacity: 3, remaining: 1, attendees: ['Ayşe', 'Ali'] });
  });

  it('info, konser yoksa NotFoundError fırlatır', () => {
    const s = new GigService();
    expect(() => s.info(9)).toThrow(NotFoundError);
  });

  it('Kayıt sırasında hata veren book, katılımcı listesini değiştirmez', () => {
    const s = new GigService();
    const id = s.createGig('Rock', 2);
    s.book(id, 'Ali');
    const before = s.info(id);
    expect(() => s.book(id, 'Ali')).toThrow(RangeError);
    expect(s.info(id)).toEqual(before);
  });

  it('Dolu konsere yapılan book hatası kayıtları değiştirmez', () => {
    const s = new GigService();
    const id = s.createGig('Rock', 1);
    s.book(id, 'Ali');
    const before = s.info(id);
    expect(() => s.book(id, 'Ayşe')).toThrow(RangeError);
    expect(s.info(id)).toEqual(before);
  });

  it('Kayıtlı olmayan kişi için cancel hatası kayıtları değiştirmez', () => {
    const s = new GigService();
    const id = s.createGig('Rock', 2);
    s.book(id, 'Ali');
    const before = s.info(id);
    expect(() => s.cancel(id, 'Ayşe')).toThrow(RangeError);
    expect(s.info(id)).toEqual(before);
  });
});

describe('gig api', () => {
  it('POST /gigs geçerli veriyle 201 ve { id } döndürür', () => {
    const s = new GigService();
    const r = handle(s, { method: 'POST', path: '/gigs', body: { name: 'Rock', capacity: 2 } });
    expect(r.status).toBe(201);
    expect(r.body).toEqual({ id: 1 });
  });

  it('POST /gigs ikinci konser için id 2 döndürür', () => {
    const s = new GigService();
    handle(s, { method: 'POST', path: '/gigs', body: { name: 'Rock', capacity: 2 } });
    const r = handle(s, { method: 'POST', path: '/gigs', body: { name: 'Jazz', capacity: 2 } });
    expect(r.body).toEqual({ id: 2 });
  });

  it('POST /gigs name alanı eksikse 400 döndürür', () => {
    const s = new GigService();
    const r = handle(s, { method: 'POST', path: '/gigs', body: { capacity: 2 } });
    expect(r.status).toBe(400);
  });

  it('POST /gigs capacity alanı eksikse 400 döndürür', () => {
    const s = new GigService();
    const r = handle(s, { method: 'POST', path: '/gigs', body: { name: 'Rock' } });
    expect(r.status).toBe(400);
  });

  it('POST /gigs capacity 0 ise 400 döndürür', () => {
    const s = new GigService();
    const r = handle(s, { method: 'POST', path: '/gigs', body: { name: 'Rock', capacity: 0 } });
    expect(r.status).toBe(400);
  });

  it('POST /gigs yalnız boşluklardan oluşan name ile 400 döndürür', () => {
    const s = new GigService();
    const r = handle(s, { method: 'POST', path: '/gigs', body: { name: '  ', capacity: 2 } });
    expect(r.status).toBe(400);
  });

  it('POST /gigs capacity 1.5 ise 400 döndürür', () => {
    const s = new GigService();
    const r = handle(s, { method: 'POST', path: '/gigs', body: { name: 'Rock', capacity: 1.5 } });
    expect(r.status).toBe(400);
  });

  it('POST /gigs/<id>/bookings geçerli kişiyle 201 ve kalan yer sayısını döndürür', () => {
    const s = new GigService();
    const id = s.createGig('Rock', 2);
    const r = handle(s, { method: 'POST', path: '/gigs/' + id + '/bookings', body: { person: 'Ali' } });
    expect(r.status).toBe(201);
    expect(r.body).toEqual({ remaining: 1 });
  });

  it('POST /gigs/<id>/bookings konser yoksa 404 döndürür', () => {
    const s = new GigService();
    const r = handle(s, { method: 'POST', path: '/gigs/9/bookings', body: { person: 'Ali' } });
    expect(r.status).toBe(404);
  });

  it('POST /gigs/<id>/bookings person eksikse 409 döndürür', () => {
    const s = new GigService();
    const id = s.createGig('Rock', 2);
    const r = handle(s, { method: 'POST', path: '/gigs/' + id + '/bookings', body: {} });
    expect(r.status).toBe(409);
  });

  it('POST /gigs/<id>/bookings dolu konserde 409 döndürür', () => {
    const s = new GigService();
    const id = s.createGig('Rock', 1);
    s.book(id, 'Ali');
    const r = handle(s, { method: 'POST', path: '/gigs/' + id + '/bookings', body: { person: 'Ayşe' } });
    expect(r.status).toBe(409);
  });

  it('POST /gigs/<id>/bookings zaten kayıtlı kişide 409 döndürür', () => {
    const s = new GigService();
    const id = s.createGig('Rock', 2);
    s.book(id, 'Ali');
    const r = handle(s, { method: 'POST', path: '/gigs/' + id + '/bookings', body: { person: 'Ali' } });
    expect(r.status).toBe(409);
  });

  it('Konser yok ve person eksikken POST bookings 404 döndürür', () => {
    const s = new GigService();
    const r = handle(s, { method: 'POST', path: '/gigs/9/bookings', body: {} });
    expect(r.status).toBe(404);
  });

  it('DELETE /gigs/<id>/bookings/<person> kayıtlı kişiyi 200 ve kalan yerle siler', () => {
    const s = new GigService();
    const id = s.createGig('Rock', 2);
    s.book(id, 'Ali');
    const r = handle(s, { method: 'DELETE', path: '/gigs/' + id + '/bookings/Ali' });
    expect(r.status).toBe(200);
    expect(r.body).toEqual({ remaining: 2 });
    expect(s.info(id).attendees).toEqual([]);
  });

  it('DELETE konser yoksa 404 döndürür', () => {
    const s = new GigService();
    const r = handle(s, { method: 'DELETE', path: '/gigs/9/bookings/Ali' });
    expect(r.status).toBe(404);
  });

  it('DELETE kişi kayıtlı değilse 409 döndürür', () => {
    const s = new GigService();
    const id = s.createGig('Rock', 2);
    const r = handle(s, { method: 'DELETE', path: '/gigs/' + id + '/bookings/Ali' });
    expect(r.status).toBe(409);
  });

  it('DELETE segmentindeki yüzde kodlu ad çözülüp kayıtlı adla eşleştirilir', () => {
    const s = new GigService();
    const id = s.createGig('Rock', 2);
    s.book(id, 'Ali Veli');
    const r = handle(s, { method: 'DELETE', path: '/gigs/' + id + '/bookings/Ali%20Veli' });
    expect(r.status).toBe(200);
    expect(r.body).toEqual({ remaining: 2 });
  });

  it('GET /gigs/<id> info sonucunu 200 ile döndürür', () => {
    const s = new GigService();
    const id = s.createGig('Rock', 2);
    s.book(id, 'Ali');
    const r = handle(s, { method: 'GET', path: '/gigs/' + id });
    expect(r.status).toBe(200);
    expect(r.body).toEqual({ name: 'Rock', capacity: 2, remaining: 1, attendees: ['Ali'] });
  });

  it('GET /gigs/<id> konser yoksa 404 döndürür', () => {
    const s = new GigService();
    const r = handle(s, { method: 'GET', path: '/gigs/9' });
    expect(r.status).toBe(404);
  });

  it('Tanımsız yol, tanımsız yöntem ve sayı olmayan id 404 döndürür', () => {
    const s = new GigService();
    s.createGig('Rock', 2);
    expect(handle(s, { method: 'GET', path: '/foo' }).status).toBe(404);
    expect(handle(s, { method: 'PUT', path: '/gigs' }).status).toBe(404);
    expect(handle(s, { method: 'GET', path: '/gigs/abc' }).status).toBe(404);
    expect(handle(s, { method: 'POST', path: '/gigs/abc/bookings', body: { person: 'Ali' } }).status).toBe(404);
    expect(handle(s, { method: 'DELETE', path: '/gigs/abc/bookings/Ali' }).status).toBe(404);
  });

  it('Her hata yanıtının gövdesi yalnızca error metninden oluşur', () => {
    const s = new GigService();
    const id = s.createGig('Rock', 1);
    s.book(id, 'Ali');
    const responses = [
      handle(s, { method: 'POST', path: '/gigs', body: { capacity: 2 } }),
      handle(s, { method: 'GET', path: '/gigs/9' }),
      handle(s, { method: 'POST', path: '/gigs/' + id + '/bookings', body: { person: 'Ali' } }),
    ];
    for (const r of responses) {
      expect(Object.keys(r.body)).toEqual(['error']);
      expect(typeof r.body['error']).toBe('string');
    }
  });
});
