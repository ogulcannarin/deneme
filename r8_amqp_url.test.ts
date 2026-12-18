import { describe, it, expect } from 'vitest';
import { parseAmqpUrl } from './r8_amqp_url';

describe('parseAmqpUrl', () => {
  it('amqp://app:s3cret@broker.local:5673/shop adresini protocol amqp, user app, password s3cret, host broker.local, port 5673, vhost shop olarak ayırır', () => {
    expect(parseAmqpUrl('amqp://app:s3cret@broker.local:5673/shop')).toEqual({
      protocol: 'amqp',
      user: 'app',
      password: 's3cret',
      host: 'broker.local',
      port: 5673,
      vhost: 'shop',
    });
  });

  it('döndürülen nesne tam olarak protocol, user, password, host, port ve vhost alanlarını içerir', () => {
    const r = parseAmqpUrl('amqp://app:s3cret@broker.local:5673/shop');
    expect(Object.keys(r).sort()).toEqual(['host', 'password', 'port', 'protocol', 'user', 'vhost']);
  });

  it('fonksiyon senkrondur, bir Promise döndürmez', () => {
    const r = parseAmqpUrl('amqp://app:s3cret@broker.local:5673/shop');
    expect('then' in r).toBe(false);
    expect(r.host).toBe('broker.local');
  });

  it('bağlantı kurmadan var olmayan bir sunucu adresini de ayrıştırır', () => {
    expect(parseAmqpUrl('amqp://u:p@nonexistent.invalid:1234/x').host).toBe('nonexistent.invalid');
  });

  it('amqps:// adresinde protocol amqps olarak döner', () => {
    expect(parseAmqpUrl('amqps://app:s3cret@broker.local:5671/shop').protocol).toBe('amqps');
  });

  it('kullanıcı ve parola yoksa user ve password ikisi de guest olur', () => {
    const r = parseAmqpUrl('amqp://broker.local:5672/shop');
    expect(r.user).toBe('guest');
    expect(r.password).toBe('guest');
    expect(r.host).toBe('broker.local');
  });

  it('yalnız kullanıcı verilirse parola guest olur', () => {
    const r = parseAmqpUrl('amqp://app@broker.local:5672/shop');
    expect(r.user).toBe('app');
    expect(r.password).toBe('guest');
  });

  it('yalnız parola verilirse kullanıcı guest olur', () => {
    const r = parseAmqpUrl('amqp://:s3cret@broker.local:5672/shop');
    expect(r.user).toBe('guest');
    expect(r.password).toBe('s3cret');
  });

  it('port yoksa amqp için port 5672 olur', () => {
    expect(parseAmqpUrl('amqp://app:s3cret@broker.local/shop').port).toBe(5672);
  });

  it('port yoksa amqps için port 5671 olur', () => {
    expect(parseAmqpUrl('amqps://app:s3cret@broker.local/shop').port).toBe(5671);
  });

  it('port verilmişse varsayılan port yerine verilen port kullanılır', () => {
    expect(parseAmqpUrl('amqps://app:s3cret@broker.local:9999/shop').port).toBe(9999);
  });

  it('yol yoksa vhost / olur', () => {
    expect(parseAmqpUrl('amqp://app:s3cret@broker.local:5672').vhost).toBe('/');
  });

  it('yol yalnız / ise vhost /', () => {
    expect(parseAmqpUrl('amqp://app:s3cret@broker.local:5672/').vhost).toBe('/');
  });

  it('%2Fprod vhost olarak /prod değerine çözülür', () => {
    expect(parseAmqpUrl('amqp://app:s3cret@broker.local:5672/%2Fprod').vhost).toBe('/prod');
  });

  it('a%40b kullanıcı adı a@b değerine çözülür', () => {
    expect(parseAmqpUrl('amqp://a%40b:s3cret@broker.local:5672/shop').user).toBe('a@b');
  });

  it('yüzde kodlu parola çözülür', () => {
    expect(parseAmqpUrl('amqp://app:p%40ss%3Aword@broker.local:5672/shop').password).toBe('p@ss:word');
  });

  it('çok segmentli yol vhost için tüm kalan yol olarak alınır (a/b)', () => {
    expect(parseAmqpUrl('amqp://app:s3cret@broker.local:5672/a/b').vhost).toBe('a/b');
  });

  it('amqp ve amqps dışındaki protokol http için hata fırlatır', () => {
    expect(() => parseAmqpUrl('http://broker.local:5672/shop')).toThrow(Error);
  });

  it('amqp ve amqps dışındaki protokol https için hata fırlatır', () => {
    expect(() => parseAmqpUrl('https://app:s3cret@broker.local/shop')).toThrow(Error);
  });
});
