import { describe, it, expect } from 'vitest';
import { parseAmqpUrl } from './r8_amqp_url';

describe('parseAmqpUrl', () => {
  it('örnek adresi tüm parçalarına ayırır', () => {
    expect(parseAmqpUrl('amqp://app:s3cret@broker.local:5673/shop')).toEqual({ protocol: 'amqp', user: 'app', password: 's3cret', host: 'broker.local', port: 5673, vhost: 'shop' });
  });

  it('amqps adresinde protocol alanı amqps döner', () => {
    expect(parseAmqpUrl('amqps://app:s3cret@broker.local:5671/shop').protocol).toBe('amqps');
  });

  it('host alanı adreste yazıldığı gibi döner', () => {
    expect(parseAmqpUrl('amqp://app:s3cret@broker.local:5673/shop').host).toBe('broker.local');
  });

  it('kullanıcı ve parola yoksa ikisi de guest olur', () => {
    expect(parseAmqpUrl('amqp://broker.local/shop')).toEqual({ protocol: 'amqp', user: 'guest', password: 'guest', host: 'broker.local', port: 5672, vhost: 'shop' });
  });

  it('port yoksa amqp için 5672 kullanılır', () => {
    expect(parseAmqpUrl('amqp://broker.local/shop').port).toBe(5672);
  });

  it('port yoksa amqps için 5671 kullanılır', () => {
    expect(parseAmqpUrl('amqps://broker.local/shop').port).toBe(5671);
  });

  it('açık port değeri olduğu gibi kullanılır (amqps://h:5680 için 5680)', () => {
    expect(parseAmqpUrl('amqps://broker.local:5680/shop').port).toBe(5680);
  });

  it('yalnız kullanıcı verilirse kullanıcı korunur ve parola guest olur', () => {
    expect(parseAmqpUrl('amqp://app@broker.local/shop')).toEqual({ protocol: 'amqp', user: 'app', password: 'guest', host: 'broker.local', port: 5672, vhost: 'shop' });
  });

  it('yol yoksa vhost / olur', () => {
    expect(parseAmqpUrl('amqp://app:s3cret@broker.local:5673').vhost).toBe('/');
  });

  it('yol yalnız / ise vhost / olur', () => {
    expect(parseAmqpUrl('amqp://app:s3cret@broker.local:5673/').vhost).toBe('/');
  });

  it('kullanıcı yüzde kodlamasından çözülür: a%40b, a@b olur', () => {
    expect(parseAmqpUrl('amqp://a%40b:pw@broker.local/shop').user).toBe('a@b');
  });

  it('parola yüzde kodlamasından çözülür: p%3Aw, p:w olur', () => {
    expect(parseAmqpUrl('amqp://app:p%3Aw@broker.local/shop').password).toBe('p:w');
  });

  it('vhost yüzde kodlamasından çözülür: %2Fprod, /prod olur', () => {
    expect(parseAmqpUrl('amqp://app:s3cret@broker.local/%2Fprod').vhost).toBe('/prod');
  });

  it('vhost yüzde kodlamasından çözülür: a%40b, a@b olur', () => {
    expect(parseAmqpUrl('amqp://app:s3cret@broker.local/a%40b').vhost).toBe('a@b');
  });

  it('amqp ve amqps dışındaki http protokolü Error fırlatır', () => {
    expect(() => parseAmqpUrl('http://app:s3cret@broker.local/shop')).toThrow(Error);
  });

  it('amqp ve amqps dışındaki https protokolü Error fırlatır', () => {
    expect(() => parseAmqpUrl('https://app:s3cret@broker.local/shop')).toThrow(Error);
  });

  it('fonksiyon bağlantı kurmadan, ulaşılamayan bir host ile de nesne döner', () => {
    const result = parseAmqpUrl('amqp://app:x@no-such-host.invalid:1/');
    expect(result).toEqual({ protocol: 'amqp', user: 'app', password: 'x', host: 'no-such-host.invalid', port: 1, vhost: '/' });
  });
});
