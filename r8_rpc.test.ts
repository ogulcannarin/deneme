import { describe, it, expect } from 'vitest';
import { AMQP_URL } from './sandbox_services';
import { RpcServer, RpcClient, RpcTimeoutError, RpcRemoteError } from './r8_rpc';

let seq = 0;
function newQueue(): string {
  seq += 1;
  return `r8-test-${seq}`;
}

const sleep = (ms: number): Promise<void> => new Promise<void>((resolve) => setTimeout(resolve, ms));

async function withPair<T>(
  handler: (req: string) => Promise<string>,
  fn: (client: RpcClient) => Promise<T>,
  timeoutMs = 2000
): Promise<T> {
  const queue = newQueue();
  const server = new RpcServer(AMQP_URL, queue, handler);
  await server.start();
  const client = new RpcClient(AMQP_URL, queue, timeoutMs);
  try {
    await client.connect();
    return await fn(client);
  } finally {
    await client.close();
    await server.stop();
  }
}

describe('RPC sunucu ve istemci', () => {
  it('start sonrası istemci çağrısı sunucunun cevabını alır ve kuyruk start ile oluşturulur', async () => {
    const result = await withPair(async (req) => `C:${req}`, async (client) => client.call('x'));
    expect(result).toBe('C:x');
  });

  it('stop sonrası aynı kuyruğa gelen çağrı RpcTimeoutError ile reddedilir', async () => {
    const queue = newQueue();
    const server = new RpcServer(AMQP_URL, queue, async (req) => `E:${req}`);
    await server.start();
    await server.stop();
    const client = new RpcClient(AMQP_URL, queue, 300);
    await client.connect();
    try {
      await expect(client.call('y')).rejects.toBeInstanceOf(RpcTimeoutError);
    } finally {
      await client.close();
    }
  });

  it('RpcServer.stop() çözümlenir ve undefined değer döner', async () => {
    const queue = newQueue();
    const server = new RpcServer(AMQP_URL, queue, async (req) => req);
    await server.start();
    await expect(server.stop()).resolves.toBeUndefined();
  });

  it('RpcClient.connect() ve RpcClient.close() çözümlenir ve undefined değer döner', async () => {
    const queue = newQueue();
    const server = new RpcServer(AMQP_URL, queue, async (req) => req);
    await server.start();
    try {
      const client = new RpcClient(AMQP_URL, queue, 2000);
      await expect(client.connect()).resolves.toBeUndefined();
      await expect(client.close()).resolves.toBeUndefined();
    } finally {
      await server.stop();
    }
  });

  it('call handler a gönderilen istek metnini iletir ve handler cevabını döndürür', async () => {
    const seen: string[] = [];
    const result = await withPair(
      async (req) => {
        seen.push(req);
        return `cevap-${req}`;
      },
      async (client) => client.call('merhaba dünya')
    );
    expect(seen).toEqual(['merhaba dünya']);
    expect(result).toBe('cevap-merhaba dünya');
  });

  it('aynı istemciden aynı anda yapılan çağrılar cevap sırası farklı olsa da kendi cevabını alır', async () => {
    const handler = async (req: string): Promise<string> => {
      if (req.startsWith('slow')) await sleep(300);
      return `R:${req}`;
    };
    const [a, b] = await withPair(handler, async (client) =>
      Promise.all([client.call('slow-1'), client.call('fast-2')])
    );
    expect(a).toBe('R:slow-1');
    expect(b).toBe('R:fast-2');
  });

  it('aynı istemciden 5 eşzamanlı çağrı her biri kendi cevabını alır', async () => {
    const results = await withPair(async (req) => `N:${req}`, async (client) =>
      Promise.all([1, 2, 3, 4, 5].map((i) => client.call(`istek-${i}`)))
    );
    expect(results).toEqual(['N:istek-1', 'N:istek-2', 'N:istek-3', 'N:istek-4', 'N:istek-5']);
  });

  it('aynı sunucuya bağlı iki istemci birbirinin cevabını almaz', async () => {
    const queue = newQueue();
    const server = new RpcServer(AMQP_URL, queue, async (req) => `E:${req}`);
    await server.start();
    const c1 = new RpcClient(AMQP_URL, queue, 2000);
    const c2 = new RpcClient(AMQP_URL, queue, 2000);
    try {
      await c1.connect();
      await c2.connect();
      const [r1, r2] = await Promise.all([c1.call('a'), c2.call('b')]);
      expect(r1).toBe('E:a');
      expect(r2).toBe('E:b');
    } finally {
      await c1.close();
      await c2.close();
      await server.stop();
    }
  });

  it('sunucu yokken timeoutMs içinde cevap gelmezse call RpcTimeoutError ile reddedilir', async () => {
    const client = new RpcClient(AMQP_URL, newQueue(), 300);
    await client.connect();
    try {
      await expect(client.call('kimse yok')).rejects.toBeInstanceOf(RpcTimeoutError);
    } finally {
      await client.close();
    }
  });

  it('handler hata fırlatırsa call hata mesajını içeren RpcRemoteError ile reddedilir', async () => {
    await withPair(
      async () => {
        throw new Error('hata-xyz');
      },
      async (client) => {
        const err = await client.call('a').catch((e: unknown) => e);
        expect(err).toBeInstanceOf(RpcRemoteError);
        expect((err as Error).message).toContain('hata-xyz');
      }
    );
  });

  it('handler hatası RpcTimeoutError olarak gelmez', async () => {
    await withPair(
      async () => {
        throw new Error('hata-abc');
      },
      async (client) => {
        const err = await client.call('a').catch((e: unknown) => e);
        expect(err).not.toBeInstanceOf(RpcTimeoutError);
        expect(err).toBeInstanceOf(RpcRemoteError);
      }
    );
  });

  it('RpcTimeoutError bir Error sınıfıdır', () => {
    const e = new RpcTimeoutError('zaman aşımı');
    expect(e).toBeInstanceOf(Error);
    expect(e).toBeInstanceOf(RpcTimeoutError);
    expect(e.message).toBe('zaman aşımı');
  });

  it('RpcRemoteError bir Error sınıfıdır', () => {
    const e = new RpcRemoteError('uzak hata');
    expect(e).toBeInstanceOf(Error);
    expect(e).toBeInstanceOf(RpcRemoteError);
    expect(e.message).toBe('uzak hata');
  });
});
