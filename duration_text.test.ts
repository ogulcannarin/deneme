import { describe, it, expect } from 'vitest';
import { formatDuration } from './duration_text';

describe('formatDuration', () => {
  it("7503 saniye '2 sa 5 dk 3 sn' yazar; parçalar saat, dakika, saniye sırasıyla, aralarında tek boşlukla", () => {
    expect(formatDuration(7503)).toBe('2 sa 5 dk 3 sn');
  });

  it("90061 saniye '25 sa 1 dk 1 sn' yazar", () => {
    expect(formatDuration(90061)).toBe('25 sa 1 dk 1 sn');
  });

  it("3661 saniye '1 sa 1 dk 1 sn' yazar", () => {
    expect(formatDuration(3661)).toBe('1 sa 1 dk 1 sn');
  });

  it("3601 saniye, dakika değeri sıfır olduğu için '1 sa 1 sn' yazar", () => {
    expect(formatDuration(3601)).toBe('1 sa 1 sn');
  });

  it("3600 saniye sıfır olan dakika ve saniye parçalarını atlayıp '1 sa' yazar", () => {
    expect(formatDuration(3600)).toBe('1 sa');
  });

  it("61 saniye sıfır olan saat parçasını atlayıp '1 dk 1 sn' yazar", () => {
    expect(formatDuration(61)).toBe('1 dk 1 sn');
  });

  it("60 saniye sıfır olan saniye parçasını atlayıp '1 dk' yazar", () => {
    expect(formatDuration(60)).toBe('1 dk');
  });

  it("7200 saniye '2 sa' yazar", () => {
    expect(formatDuration(7200)).toBe('2 sa');
  });

  it("3660 saniye '1 sa 1 dk' yazar, sıfır saniye parçası atlanır", () => {
    expect(formatDuration(3660)).toBe('1 sa 1 dk');
  });

  it("1 saniye '1 sn' yazar", () => {
    expect(formatDuration(1)).toBe('1 sn');
  });

  it("3599 saniye '59 dk 59 sn' yazar; dakika ve saniye 59 değerini alabilir", () => {
    expect(formatDuration(3599)).toBe('59 dk 59 sn');
  });

  it("0 saniye '0 sn' yazar", () => {
    expect(formatDuration(0)).toBe('0 sn');
  });

  it("86400 saniye gün birimi kullanmadan '24 sa' yazar", () => {
    expect(formatDuration(86400)).toBe('24 sa');
  });

  it("90000 saniye '25 sa' yazar; saat sayısı 24'ü geçebilir", () => {
    expect(formatDuration(90000)).toBe('25 sa');
  });

  it("360000 saniye '100 sa' yazar; saat sayısı sınırsız artar", () => {
    expect(formatDuration(360000)).toBe('100 sa');
  });

  it("formatDuration sayı alır ve sonucu string olarak döndürür", () => {
    const result = formatDuration(61);
    expect(typeof result).toBe('string');
    expect(result).toBe('1 dk 1 sn');
  });
});
