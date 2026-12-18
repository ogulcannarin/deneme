import { describe, it, expect } from 'vitest';
import { RpcServer, RpcClient, RpcTimeoutError, RpcRemoteError } from './r8_rpc';
import { AMQP_URL } from './sandbox_services';

function sleep(ms: number): Promise<void> {
  return new Promise((resolve) => setTimeout(resolve, ms));
}

async function withPair(
  queue: string,
  handler: (req: string) => Promise<string>,
  timeoutMs: number,
  body: (client: RpcClient) => Promise<void>
): Promise<void> {
  const server = new RpcServer(AMQP_URL, queue, handler);
  await server.start();
  const client = new RpcClient(AMQP_URL, queue, timeoutMs);
  await client.connect();
  try {
    await body(client);
  } finally {
    await client.close();
    await server.stop();
  }
}

describe('RpcTimeoutError ve RpcRemoteError', () => {
  it('RpcTimeoutError ve RpcRemoteError, Error sınıfından türeyen dışa açık sınıflardır', () => {
    const t = new RpcTimeoutError('zaman aşımı');
    const r = new RpcRemoteError('uzak hata');
    expect(t).toBeInstanceOf(Error);
    expect(t).toBeInstanceOf(RpcTimeoutError);
    expect(r).toBeInstanceOf(Error);
    expect(r).toBeInstanceOf(RpcRemoteError);
  });
});

describe('RpcClient.call', () => {
  it('call, sunucu handler\'ının döndürdüğü metni çözer', async () => {
    await withPair('r8-echo', async (r) => 'echo:' + r, 2000, async (client) => {
      expect(await client.call('merhaba')).toBe('echo:merhaba');
    });
  });

  it('Aynı istemciden aynı anda yapılan çağrılar, cevaplar farklı sırada gelse bile her biri kendi cevabını alır', async () => {
    const handler = async (r: string) => {
      if (r.startsWith('slow')) await sleep(300);
      return 'R:' + r;
    };
    await withPair('r8-concurrent', handler, 3000, async (client) => {
      const results = await Promise.all([
        client.call('slow-1'),
        client.call('fast-2'),
        client.call('fast-3'),
      ]);
      expect(results).toEqual(['R:slow-1', 'R:fast-2', 'R:fast-3']);
    });
  });

  it('Aynı sunucuya bağlı iki istemci birbirinin cevabını almaz', async () => {
    const queue = 'r8-two-clients';
    const server = new RpcServer(AMQP_URL, queue, async (r) => {
      await sleep(50);
      return 'S:' + r;
    });
    await server.start();
    const a = new RpcClient(AMQP_URL, queue, 3000);
    const b = new RpcClient(AMQP_URL, queue, 3000);
    await a.connect();
    await b.connect();
    try {
      const results = await Promise.all([
        a.call('a1'),
        b.call('b1'),
        a.call('a2'),
        b.call('b2'),
      ]);
      expect(results).toEqual(['S:a1', 'S:b1', 'S:a2', 'S:b2']);
    } finally {
      await a.close();
      await b.close();
      await server.stop();
    }
  });

  it('timeoutMs içinde cevap gelmezse (sunucu yoksa) call RpcTimeoutError ile reddedilir', async () => {
    const client = new RpcClient(AMQP_URL, 'r8-nobody-listens', 300);
    await client.connect();
    let err: unknown = undefined;
    try {
      await client.call('x');
    } catch (e) {
      err = e;
    } finally {
      await client.close();
    }
    expect(err).toBeInstanceOf(RpcTimeoutError);
  });

  it('Her call çağrısı kendi timeoutMs süresine sahiptir: 400 ms limitli istemcide 250 ms süren üç ardışık çağrı başarılıdır', async () => {
    const handler = async (r: string) => {
      await sleep(250);
      return 'T:' + r;
    };
    await withPair('r8-per-call', handler, 400, async (client) => {
      expect(await client.call('1')).toBe('T:1');
      expect(await client.call('2')).toBe('T:2');
      expect(await client.call('3')).toBe('T:3');
    });
  });

  it('handler hata fırlatırsa call, hata mesajını içeren RpcRemoteError ile reddedilir', async () => {
    const handler = async (_r: string): Promise<string> => {
      throw new Error('kaboom-42');
    };
    await withPair('r8-remote-error', handler, 2000, async (client) => {
      let err: unknown = undefined;
      try {
        await client.call('x');
      } catch (e) {
        err = e;
      }
      expect(err).toBeInstanceOf(RpcRemoteError);
      expect((err as Error).message).toContain('kaboom-42');
    });
  });
});

describe('RpcServer ve RpcClient yaşam döngüsü', () => {
  it('RpcServer.start() ve RpcServer.stop() Promise<void> olarak çözülür', async () => {
    const server = new RpcServer(AMQP_URL, 'r8-lifecycle-server', async (r) => r);
    await expect(server.start()).resolves.toBeUndefined();
    await expect(server.stop()).resolves.toBeUndefined();
  });

  it('RpcClient.connect() ve RpcClient.close() Promise<void> olarak çözülür', async () => {
    const client = new RpcClient(AMQP_URL, 'r8-lifecycle-client', 1000);
    await expect(client.connect()).resolves.toBeUndefined();
    await expect(client.close()).resolves.toBeUndefined();
  });
});
