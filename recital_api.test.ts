import { describe, it, expect } from 'vitest';
import { GigService, NotFoundError } from './recital_service';
import { handle } from './recital_api';

function bookingsGig(capacity: number): { s: GigService; id: number } {
  const s = new GigService();
  const id = s.createGig('Konser', capacity);
  return { s, id };
}

describe('GigService', () => {
  it('createGig ilk kimliği 1 döndürür ve her yeni konserde 1 artar', () => {
    const s = new GigService();
    expect(s.createGig('A', 1)).toBe(1);
    expect(s.createGig('B', 1)).toBe(2);
    expect(s.createGig('C', 5)).toBe(3);
  });

  it('createGig boş veya yalnız boşluklardan oluşan ad için RangeError fırlatır', () => {
    const s = new GigService();
    expect(() => s.createGig('', 2)).toThrow(RangeError);
    expect(() => s.createGig('   ', 2)).toThrow(RangeError);
  });

  it('createGig kapasite 0 veya -1 için RangeError fırlatır; kapasite 1 kabul edilir', () => {
    const s = new GigService();
    expect(() => s.createGig('A', 0)).toThrow(RangeError);
    expect(() => s.createGig('A', -1)).toThrow(RangeError);
    expect(s.createGig('A', 1)).toBe(1);
  });

  it('createGig tam sayı olmayan kapasite (1.5) için RangeError fırlatır', () => {
    const s = new GigService();
    expect(() => s.createGig('A', 1.5)).toThrow(RangeError);
  });

  it('book olmayan konser için NotFoundError fırlatır', () => {
    const s = new GigService();
    expect(() => s.book(99, 'Ali')).toThrow(NotFoundError);
  });

  it('book olmayan konserde kişi boşken NotFoundError fırlatır', () => {
    const s = new GigService();
    expect(() => s.book(99, '')).toThrow(NotFoundError);
  });

  it('book boş veya yalnız boşluk olan kişi için RangeError fırlatır', () => {
    const { s, id } = bookingsGig(2);
    expect(() => s.book(id, '')).toThrow(RangeError);
    expect(() => s.book(id, '  ')).toThrow(RangeError);
  });

  it('book kapasite dolduğunda RangeError fırlatır; kapasite tam dolana kadar kabul eder', () => {
    const { s, id } = bookingsGig(2);
    s.book(id, 'Ali');
    s.book(id, 'Veli');
    expect(s.info(id).remaining).toBe(0);
    expect(() => s.book(id, 'Ayşe')).toThrow(RangeError);
  });

  it('book kişi zaten kayıtlıysa RangeError fırlatır', () => {
    const { s, id } = bookingsGig(3);
    s.book(id, 'Ali');
    expect(() => s.book(id, 'Ali')).toThrow(RangeError);
  });

  it('book başarılı olunca kişi katılımcılara eklenir ve boş yer bir azalır', () => {
    const { s, id } = bookingsGig(3);
    s.book(id, 'Ali');
    expect(s.info(id)).toEqual({ name: 'Konser', capacity: 3, remaining: 2, attendees: ['Ali'] });
  });

  it('cancel olmayan konser için NotFoundError fırlatır', () => {
    const s = new GigService();
    expect(() => s.cancel(99, 'Ali')).toThrow(NotFoundError);
  });

  it('cancel kayıtlı olmayan kişi için RangeError fırlatır', () => {
    const { s, id } = bookingsGig(2);
    expect(() => s.cancel(id, 'Ali')).toThrow(RangeError);
  });

  it('cancel başarılı olunca kişi katılımcılardan çıkar ve boş yer bir artar', () => {
    const { s, id } = bookingsGig(3);
    s.book(id, 'Ali');
    s.book(id, 'Veli');
    s.cancel(id, 'Ali');
    expect(s.info(id)).toEqual({ name: 'Konser', capacity: 3, remaining: 2, attendees: ['Veli'] });
  });

  it('info name, capacity, remaining ve attendees alanlarını döndürür; katılımcılar kayıt sırasındadır', () => {
    const { s, id } = bookingsGig(4);
    s.book(id, 'Veli');
    s.book(id, 'Ali');
    s.book(id, 'Ayşe');
    expect(s.info(id)).toEqual({ name: 'Konser', capacity: 4, remaining: 1, attendees: ['Veli', 'Ali', 'Ayşe'] });
  });

  it('info olmayan konser için NotFoundError fırlatır', () => {
    const s = new GigService();
    expect(() => s.info(5)).toThrow(NotFoundError);
  });

  it('Hata fırlatan book ve cancel çağrıları kayıtlı veriyi değiştirmez', () => {
    const { s, id } = bookingsGig(1);
    s.book(id, 'Ali');
    const before = s.info(id);
    expect(() => s.book(id, 'Veli')).toThrow(RangeError);
    expect(() => s.book(id, 'Ali')).toThrow(RangeError);
    expect(() => s.cancel(id, 'Veli')).toThrow(RangeError);
    expect(s.info(id)).toEqual(before);
  });
});

describe('handle', () => {
  it('POST /gigs geçerli gövdeyle 201 ve { id } döndürür', () => {
    const s = new GigService();
    const r = handle(s, { method: 'POST', path: '/gigs', body: { name: 'Konser', capacity: 2 } });
    expect(r).toEqual({ status: 201, body: { id: 1 } });
  });

  it('POST /gigs eksik veya geçersiz alanla 400 ve { error } döndürür', () => {
    const s = new GigService();
    const missing = handle(s, { method: 'POST', path: '/gigs', body: { name: 'Konser' } });
    expect(missing.status).toBe(400);
    expect(typeof missing.body['error']).toBe('string');
    const wrongType = handle(s, { method: 'POST', path: '/gigs', body: { name: 'Konser', capacity: '2' } });
    expect(wrongType.status).toBe(400);
    expect(typeof wrongType.body['error']).toBe('string');
  });

  it('POST /gigs kapasite 0 ile 400 döndürür', () => {
    const s = new GigService();
    const r = handle(s, { method: 'POST', path: '/gigs', body: { name: 'Konser', capacity: 0 } });
    expect(r.status).toBe(400);
    expect(typeof r.body['error']).toBe('string');
  });

  it('POST /gigs boşluk adıyla 400 döndürür', () => {
    const s = new GigService();
    const r = handle(s, { method: 'POST', path: '/gigs', body: { name: '   ', capacity: 2 } });
    expect(r.status).toBe(400);
    expect(typeof r.body['error']).toBe('string');
  });

  it('POST /gigs/<id>/bookings başarılı olunca 201 ve { remaining } döndürür', () => {
    const s = new GigService();
    handle(s, { method: 'POST', path: '/gigs', body: { name: 'Konser', capacity: 3 } });
    const r = handle(s, { method: 'POST', path: '/gigs/1/bookings', body: { person: 'Ali' } });
    expect(r).toEqual({ status: 201, body: { remaining: 2 } });
  });

  it('POST /gigs/<id>/bookings olmayan konser için 404 döndürür', () => {
    const s = new GigService();
    const r = handle(s, { method: 'POST', path: '/gigs/9/bookings', body: { person: 'Ali' } });
    expect(r.status).toBe(404);
    expect(typeof r.body['error']).toBe('string');
  });

  it('POST /gigs/<id>/bookings kural hatasında 409 döndürür', () => {
    const s = new GigService();
    handle(s, { method: 'POST', path: '/gigs', body: { name: 'Konser', capacity: 1 } });
    handle(s, { method: 'POST', path: '/gigs/1/bookings', body: { person: 'Ali' } });
    const full = handle(s, { method: 'POST', path: '/gigs/1/bookings', body: { person: 'Veli' } });
    expect(full.status).toBe(409);
    expect(typeof full.body['error']).toBe('string');
    const dup = handle(s, { method: 'POST', path: '/gigs/1/bookings', body: { person: 'Ali' } });
    expect(dup.status).toBe(409);
    expect(typeof dup.body['error']).toBe('string');
  });

  it('POST /gigs/<id>/bookings person eksikse 409 döndürür', () => {
    const s = new GigService();
    handle(s, { method: 'POST', path: '/gigs', body: { name: 'Konser', capacity: 2 } });
    const r = handle(s, { method: 'POST', path: '/gigs/1/bookings', body: {} });
    expect(r.status).toBe(409);
    expect(typeof r.body['error']).toBe('string');
  });

  it('POST /gigs/<id>/bookings boşluktan oluşan person için 409 döndürür', () => {
    const s = new GigService();
    handle(s, { method: 'POST', path: '/gigs', body: { name: 'Konser', capacity: 2 } });
    const r = handle(s, { method: 'POST', path: '/gigs/1/bookings', body: { person: '  ' } });
    expect(r.status).toBe(409);
    expect(typeof r.body['error']).toBe('string');
  });

  it('DELETE /gigs/<id>/bookings/<person> başarılı olunca 200 ve { remaining } döndürür', () => {
    const s = new GigService();
    handle(s, { method: 'POST', path: '/gigs', body: { name: 'Konser', capacity: 2 } });
    handle(s, { method: 'POST', path: '/gigs/1/bookings', body: { person: 'Ali' } });
    const r = handle(s, { method: 'DELETE', path: '/gigs/1/bookings/Ali' });
    expect(r).toEqual({ status: 200, body: { remaining: 2 } });
  });

  it('DELETE yol parçasındaki kişi adı yüzde-kodlamayla çözülür ve eşleştirilir', () => {
    const s = new GigService();
    handle(s, { method: 'POST', path: '/gigs', body: { name: 'Konser', capacity: 2 } });
    handle(s, { method: 'POST', path: '/gigs/1/bookings', body: { person: 'Ali Veli' } });
    const r = handle(s, { method: 'DELETE', path: '/gigs/1/bookings/Ali%20Veli' });
    expect(r).toEqual({ status: 200, body: { remaining: 2 } });
  });

  it('DELETE olmayan konser için 404 döndürür', () => {
    const s = new GigService();
    const r = handle(s, { method: 'DELETE', path: '/gigs/9/bookings/Ali' });
    expect(r.status).toBe(404);
    expect(typeof r.body['error']).toBe('string');
  });

  it('DELETE kayıtlı olmayan kişi için 409 döndürür', () => {
    const s = new GigService();
    handle(s, { method: 'POST', path: '/gigs', body: { name: 'Konser', capacity: 2 } });
    const r = handle(s, { method: 'DELETE', path: '/gigs/1/bookings/Ali' });
    expect(r.status).toBe(409);
    expect(typeof r.body['error']).toBe('string');
  });

  it('GET /gigs/<id> konser bilgisini 200 ile döndürür', () => {
    const s = new GigService();
    handle(s, { method: 'POST', path: '/gigs', body: { name: 'Konser', capacity: 3 } });
    handle(s, { method: 'POST', path: '/gigs/1/bookings', body: { person: 'Ali' } });
    const r = handle(s, { method: 'GET', path: '/gigs/1' });
    expect(r).toEqual({ status: 200, body: { name: 'Konser', capacity: 3, remaining: 2, attendees: ['Ali'] } });
  });

  it('info sonucu ile GET /gigs/<id> gövdesi aynıdır', () => {
    const s = new GigService();
    const id = s.createGig('Konser', 2);
    s.book(id, 'Veli');
    const info = s.info(id);
    const r = handle(s, { method: 'GET', path: '/gigs/1' });
    expect(r.status).toBe(200);
    expect(r.body).toEqual(info);
  });

  it('GET /gigs/<id> olmayan konser için 404 döndürür', () => {
    const s = new GigService();
    const r = handle(s, { method: 'GET', path: '/gigs/7' });
    expect(r.status).toBe(404);
    expect(typeof r.body['error']).toBe('string');
  });

  it('Tanımsız yöntem veya yol 404 döndürür', () => {
    const s = new GigService();
    handle(s, { method: 'POST', path: '/gigs', body: { name: 'Konser', capacity: 2 } });
    const put = handle(s, { method: 'PUT', path: '/gigs/1' });
    expect(put.status).toBe(404);
    expect(typeof put.body['error']).toBe('string');
    const other = handle(s, { method: 'GET', path: '/other' });
    expect(other.status).toBe(404);
    expect(typeof other.body['error']).toBe('string');
  });

  it('Sayı olmayan <id> 404 döndürür', () => {
    const s = new GigService();
    handle(s, { method: 'POST', path: '/gigs', body: { name: 'Konser', capacity: 2 } });
    for (const p of ['/gigs/abc', '/gigs/-1', '/gigs/1.5']) {
      const r = handle(s, { method: 'GET', path: p });
      expect(r.status).toBe(404);
      expect(typeof r.body['error']).toBe('string');
    }
  });
});
