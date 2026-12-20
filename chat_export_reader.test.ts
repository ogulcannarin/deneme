import { describe, it, expect } from 'vitest';
import { parseChat, countByAuthor } from './chat_export_reader';

describe('parseChat', () => {
  it('tek bir başlık satırını time, author ve text alanlarına ayırır', () => {
    const result = parseChat('12.03.2026 14:05 - Ayşe: selam');
    expect(result).toEqual([{ time: '12.03.2026 14:05', author: 'Ayşe', text: 'selam' }]);
  });

  it('time alanı satırdaki tarih ve saat yazısını aynen tutar', () => {
    const result = parseChat('01.02.2025 09:30 - Ali: merhaba');
    expect(result[0].time).toBe('01.02.2025 09:30');
  });

  it('text alanı iki nokta-boşluktan sonraki metindir ve ilk iki nokta yazar adını bitirir', () => {
    const result = parseChat('12.03.2026 14:05 - Ali: saat 14:05: tamam');
    expect(result[0].author).toBe('Ali');
    expect(result[0].text).toBe('saat 14:05: tamam');
  });

  it('mesajları dışa aktarımdaki sırayla döndürür', () => {
    const text = '12.03.2026 14:05 - Ayşe: birinci\n12.03.2026 14:06 - Ali: ikinci\n12.03.2026 14:07 - Ayşe: üçüncü';
    const result = parseChat(text);
    expect(result.map((m) => m.text)).toEqual(['birinci', 'ikinci', 'üçüncü']);
  });

  it('başlık olmayan devam satırlarını önceki mesaja satır sonlarıyla birleştirir', () => {
    const text = '12.03.2026 14:05 - Ayşe: satır1\nsatır2\nsatır3\n12.03.2026 14:06 - Ali: tamam';
    const result = parseChat(text);
    expect(result.length).toBe(2);
    expect(result[0].text).toBe('satır1\nsatır2\nsatır3');
  });

  it('devam satırındaki iki nokta başlık sayılmaz, mesaj metnine eklenir', () => {
    const result = parseChat('12.03.2026 14:05 - Ayşe: x\nnot: y');
    expect(result.length).toBe(1);
    expect(result[0].text).toBe('x\nnot: y');
  });

  it('çok satırlı mesajın time ve author alanları başlık satırından gelir', () => {
    const result = parseChat('12.03.2026 14:05 - Ayşe: a\nb');
    expect(result[0]).toEqual({ time: '12.03.2026 14:05', author: 'Ayşe', text: 'a\nb' });
  });

  it('CRLF satır sonlarındaki sondaki \r karakteri mesaj metnine girmez', () => {
    const result = parseChat('12.03.2026 14:05 - Ayşe: satır1\r\nsatır2\r\n12.03.2026 14:06 - Ali: tamam');
    expect(result[0].text).toBe('satır1\nsatır2');
    expect(result[0].text.includes('\r')).toBe(false);
  });

  it('CRLF satırında time, author ve text alanlarında \r kalmaz', () => {
    const result = parseChat('12.03.2026 14:05 - Ayşe: selam\r\n12.03.2026 14:06 - Ali: tamam');
    expect(result[0]).toEqual({ time: '12.03.2026 14:05', author: 'Ayşe', text: 'selam' });
    expect(result[1].text).toBe('tamam');
  });

  it('yazarsız zaman damgalı satır mesaj üretmez ve atlanır', () => {
    const text = '12.03.2026 14:05 - Ayşe: selam\n12.03.2026 14:00 - Ayşe gruba katıldı\n12.03.2026 14:06 - Ali: tamam';
    const result = parseChat(text);
    expect(result.length).toBe(2);
    expect(result.map((m) => m.author)).toEqual(['Ayşe', 'Ali']);
  });

  it('atlanan satırdan sonra gelen başlıksız satır önceki mesaja eklenmez ve atılır', () => {
    const text = '12.03.2026 14:05 - Ayşe: ilk\n12.03.2026 14:00 - Ayşe gruba katıldı\nyeni satır';
    const result = parseChat(text);
    expect(result).toEqual([{ time: '12.03.2026 14:05', author: 'Ayşe', text: 'ilk' }]);
  });

  it('ilk başlıktan önce gelen devam satırı atılır', () => {
    const result = parseChat('devam satırı\n12.03.2026 14:05 - Ayşe: selam');
    expect(result).toEqual([{ time: '12.03.2026 14:05', author: 'Ayşe', text: 'selam' }]);
  });
});

describe('countByAuthor', () => {
  it('her yazarın gönderdiği mesaj sayısını döndürür', () => {
    const text = '12.03.2026 14:05 - Ayşe: a\n12.03.2026 14:06 - Ali: b\n12.03.2026 14:07 - Ayşe: c';
    expect(countByAuthor(text)).toEqual({ Ayşe: 2, Ali: 1 });
  });

  it('çok satırlı mesaj tek mesaj sayılır, devam satırları sayıya eklenmez', () => {
    const text = '12.03.2026 14:05 - Ayşe: a\nb\nc\n12.03.2026 14:06 - Ali: x\ny';
    expect(countByAuthor(text)).toEqual({ Ayşe: 1, Ali: 1 });
  });

  it('yazarsız zaman damgalı satırlar sayılmaz', () => {
    const text = '12.03.2026 14:05 - Ayşe: selam\n12.03.2026 14:00 - Ali gruba katıldı';
    expect(countByAuthor(text)).toEqual({ Ayşe: 1 });
  });

  it('CRLF satırlı dışa aktarımda sayılar mesaj başına doğrudur', () => {
    const text = '12.03.2026 14:05 - Ayşe: a\r\nb\r\n12.03.2026 14:06 - Ayşe: c\r\n';
    expect(countByAuthor(text)).toEqual({ Ayşe: 2 });
  });
});
