import { describe, it, expect } from 'vitest';
import { VoteService, NotFoundError } from './vote_service';
import { handle } from './vote_api';

function call(svc: VoteService, method: string, path: string, body?: Record<string, unknown>) {
  return handle(svc, { method, path, body });
}

describe('VoteService', () => {
  it('create ilk anketin kimliğini 1 yapar ve sonraki anketlere 2, 3 diye artan kimlik verir', () => {
    const svc = new VoteService();
    expect(svc.create('Soru 1?', ['a', 'b'])).toBe(1);
    expect(svc.create('Soru 2?', ['a', 'b'])).toBe(2);
    expect(svc.create('Soru 3?', ['a', 'b'])).toBe(3);
  });

  it('create boş veya boşluktan oluşan soruyu RangeError ile reddeder', () => {
    const svc = new VoteService();
    expect(() => svc.create('', ['a', 'b'])).toThrow(RangeError);
    expect(() => svc.create('   ', ['a', 'b'])).toThrow(RangeError);
  });

  it('create 2 seçenekten az seçenekle RangeError fırlatır', () => {
    const svc = new VoteService();
    expect(() => svc.create('Soru?', ['tek'])).toThrow(RangeError);
    expect(() => svc.create('Soru?', [])).toThrow(RangeError);
  });

  it('create tam 2 seçenekle anket oluşturur', () => {
    const svc = new VoteService();
    const id = svc.create('Soru?', ['a', 'b']);
    expect(id).toBe(1);
    expect(svc.results(id)).toEqual({ a: 0, b: 0 });
  });

  it('create boş veya boşluktan oluşan seçeneği RangeError ile reddeder', () => {
    const svc = new VoteService();
    expect(() => svc.create('Soru?', ['a', ''])).toThrow(RangeError);
    expect(() => svc.create('Soru?', ['a', '  '])).toThrow(RangeError);
  });

  it('create tekrar eden seçenekleri RangeError ile reddeder', () => {
    const svc = new VoteService();
    expect(() => svc.create('Soru?', ['a', 'a'])).toThrow(RangeError);
  });

  it('vote oyu kaydeder ve results o seçeneğin sayısını artırır', () => {
    const svc = new VoteService();
    const id = svc.create('Soru?', ['elma', 'armut']);
    svc.vote(id, 'Ali', 'elma');
    expect(svc.results(id)).toEqual({ elma: 1, armut: 0 });
  });

  it('vote olmayan anket için NotFoundError fırlatır', () => {
    const svc = new VoteService();
    expect(() => svc.vote(99, 'Ali', 'elma')).toThrow(NotFoundError);
  });

  it('NotFoundError sınıfı Error sınıfından türetilmiştir', () => {
    const e = new NotFoundError('x');
    expect(e).toBeInstanceOf(Error);
    expect(e).toBeInstanceOf(NotFoundError);
  });

  it('vote anketin seçeneği olmayan bir seçenek için RangeError fırlatır', () => {
    const svc = new VoteService();
    const id = svc.create('Soru?', ['elma', 'armut']);
    expect(() => svc.vote(id, 'Ali', 'kiraz')).toThrow(RangeError);
  });

  it('vote boş veya boşluktan oluşan seçmen adıyla RangeError fırlatır', () => {
    const svc = new VoteService();
    const id = svc.create('Soru?', ['elma', 'armut']);
    expect(() => svc.vote(id, '', 'elma')).toThrow(RangeError);
    expect(() => svc.vote(id, '  ', 'elma')).toThrow(RangeError);
  });

  it('vote aynı seçmen farklı bir seçeneğe yeniden oy verirse hata fırlatmaz, eski oyu geri alır ve yeni seçeneği sayar', () => {
    const svc = new VoteService();
    const id = svc.create('Soru?', ['elma', 'armut']);
    svc.vote(id, 'Ali', 'elma');
    expect(() => svc.vote(id, 'Ali', 'armut')).not.toThrow();
    expect(svc.results(id)).toEqual({ elma: 0, armut: 1 });
  });

  it('vote ilk oyda true, aynı seçmenin sonraki oyunda false döndürür', () => {
    const svc = new VoteService();
    const id = svc.create('Soru?', ['elma', 'armut']);
    expect(svc.vote(id, 'Ali', 'elma')).toBe(true);
    expect(svc.vote(id, 'Ali', 'armut')).toBe(false);
  });

  it('vote aynı seçmen aynı seçeneğe yeniden oy verirse sayım değişmez', () => {
    const svc = new VoteService();
    const id = svc.create('Soru?', ['elma', 'armut']);
    svc.vote(id, 'Ali', 'elma');
    svc.vote(id, 'Ali', 'elma');
    expect(svc.results(id)).toEqual({ elma: 1, armut: 0 });
  });

  it('vote aynı seçmen oyunu değiştirdikten sonra tekrar değiştirebilir', () => {
    const svc = new VoteService();
    const id = svc.create('Soru?', ['elma', 'armut']);
    svc.vote(id, 'Ali', 'elma');
    svc.vote(id, 'Ali', 'armut');
    svc.vote(id, 'Ali', 'elma');
    expect(svc.results(id)).toEqual({ elma: 1, armut: 0 });
  });

  it('vote bir seçmenin oy değişikliği diğer seçmenlerin oylarını etkilemez', () => {
    const svc = new VoteService();
    const id = svc.create('Soru?', ['elma', 'armut']);
    svc.vote(id, 'Ali', 'elma');
    svc.vote(id, 'Ayşe', 'elma');
    svc.vote(id, 'Ali', 'armut');
    expect(svc.results(id)).toEqual({ elma: 1, armut: 1 });
  });

  it('vote oy değiştirirken bilinmeyen seçenek RangeError fırlatır ve eski oy korunur', () => {
    const svc = new VoteService();
    const id = svc.create('Soru?', ['elma', 'armut']);
    svc.vote(id, 'Ali', 'elma');
    expect(() => svc.vote(id, 'Ali', 'kiraz')).toThrow(RangeError);
    expect(svc.results(id)).toEqual({ elma: 1, armut: 0 });
  });

  it('vote kapalı anket: oy değiştirme RangeError fırlatır ve sayım değişmez', () => {
    const svc = new VoteService();
    const id = svc.create('Soru?', ['elma', 'armut']);
    svc.vote(id, 'Ali', 'elma');
    svc.close(id);
    expect(() => svc.vote(id, 'Ali', 'armut')).toThrow(RangeError);
    expect(svc.results(id)).toEqual({ elma: 1, armut: 0 });
  });

  it('aynı seçmen farklı bir ankette oy verebilir', () => {
    const svc = new VoteService();
    const a = svc.create('Soru A?', ['elma', 'armut']);
    const b = svc.create('Soru B?', ['elma', 'armut']);
    svc.vote(a, 'Ali', 'elma');
    expect(() => svc.vote(b, 'Ali', 'armut')).not.toThrow();
    expect(svc.results(b)).toEqual({ elma: 0, armut: 1 });
  });

  it('vote kapalı bir ankete RangeError fırlatır', () => {
    const svc = new VoteService();
    const id = svc.create('Soru?', ['elma', 'armut']);
    svc.close(id);
    expect(() => svc.vote(id, 'Ali', 'elma')).toThrow(RangeError);
    expect(svc.results(id)).toEqual({ elma: 0, armut: 0 });
  });

  it('close anketi kapatır ve isOpen false döndürür', () => {
    const svc = new VoteService();
    const id = svc.create('Soru?', ['elma', 'armut']);
    expect(svc.isOpen(id)).toBe(true);
    svc.close(id);
    expect(svc.isOpen(id)).toBe(false);
  });

  it('close olmayan anket için NotFoundError fırlatır', () => {
    const svc = new VoteService();
    expect(() => svc.close(99)).toThrow(NotFoundError);
  });

  it('kapalı bir anketi tekrar kapatmak hata fırlatmaz', () => {
    const svc = new VoteService();
    const id = svc.create('Soru?', ['elma', 'armut']);
    svc.close(id);
    expect(() => svc.close(id)).not.toThrow();
    expect(svc.isOpen(id)).toBe(false);
  });

  it('isOpen yeni oluşturulan anket için true döndürür', () => {
    const svc = new VoteService();
    const id = svc.create('Soru?', ['elma', 'armut']);
    expect(svc.isOpen(id)).toBe(true);
  });

  it('question oluşturulurken verilen soru metnini döndürür', () => {
    const svc = new VoteService();
    const id = svc.create('En iyi meyve?', ['elma', 'armut']);
    expect(svc.question(id)).toBe('En iyi meyve?');
  });

  it('results oy almayan seçenekleri 0 olarak listeler', () => {
    const svc = new VoteService();
    const id = svc.create('Soru?', ['elma', 'armut', 'kiraz']);
    svc.vote(id, 'Ali', 'elma');
    expect(svc.results(id)).toEqual({ elma: 1, armut: 0, kiraz: 0 });
  });

  it('results olmayan anket için NotFoundError fırlatır', () => {
    const svc = new VoteService();
    expect(() => svc.results(99)).toThrow(NotFoundError);
  });

  it('winner en çok oy alan seçeneği döndürür', () => {
    const svc = new VoteService();
    const id = svc.create('Soru?', ['elma', 'armut', 'kiraz']);
    svc.vote(id, 'Ali', 'armut');
    svc.vote(id, 'Ayşe', 'elma');
    svc.vote(id, 'Veli', 'armut');
    expect(svc.winner(id)).toBe('armut');
  });

  it('winner hiç oy yoksa null döndürür', () => {
    const svc = new VoteService();
    const id = svc.create('Soru?', ['elma', 'armut']);
    expect(svc.winner(id)).toBeNull();
  });

  it('winner en yüksek oyda eşitlik varsa null döndürür', () => {
    const svc = new VoteService();
    const id = svc.create('Soru?', ['elma', 'armut']);
    svc.vote(id, 'Ali', 'elma');
    svc.vote(id, 'Ayşe', 'armut');
    expect(svc.winner(id)).toBeNull();
  });
});

describe('handle', () => {
  it('POST /polls geçerli veriyle 201 ve { id } döndürür', () => {
    const svc = new VoteService();
    const res = call(svc, 'POST', '/polls', { question: 'Soru?', options: ['a', 'b'] });
    expect(res.status).toBe(201);
    expect(res.body).toEqual({ id: 1 });
  });

  it('POST /polls eksik alan içeren veriyle 400 döndürür', () => {
    const svc = new VoteService();
    expect(call(svc, 'POST', '/polls', { question: 'Soru?' }).status).toBe(400);
    expect(call(svc, 'POST', '/polls', { options: ['a', 'b'] }).status).toBe(400);
  });

  it('POST /polls yanlış tipte alan içeren veriyle 400 döndürür', () => {
    const svc = new VoteService();
    expect(call(svc, 'POST', '/polls', { question: 5, options: ['a', 'b'] }).status).toBe(400);
    expect(call(svc, 'POST', '/polls', { question: 'Soru?', options: 'abc' }).status).toBe(400);
    expect(call(svc, 'POST', '/polls', { question: 'Soru?', options: [1, 2] }).status).toBe(400);
  });

  it('POST /polls geçersiz anket verisiyle 400 döndürür ve anket oluşturmaz', () => {
    const svc = new VoteService();
    expect(call(svc, 'POST', '/polls', { question: '  ', options: ['a', 'b'] }).status).toBe(400);
    expect(call(svc, 'POST', '/polls', { question: 'Soru?', options: ['a'] }).status).toBe(400);
    expect(call(svc, 'POST', '/polls', { question: 'Soru?', options: ['a', ''] }).status).toBe(400);
    expect(call(svc, 'POST', '/polls', { question: 'Soru?', options: ['a', 'a'] }).status).toBe(400);
    const ok = call(svc, 'POST', '/polls', { question: 'Soru?', options: ['a', 'b'] });
    expect(ok.body).toEqual({ id: 1 });
  });

  it('POST /polls/<id>/votes geçerli oyda 201 ve güncel { results } döndürür', () => {
    const svc = new VoteService();
    const id = svc.create('Soru?', ['elma', 'armut']);
    const res = call(svc, 'POST', `/polls/${id}/votes`, { voter: 'Ali', option: 'elma' });
    expect(res.status).toBe(201);
    expect(res.body).toEqual({ results: { elma: 1, armut: 0 } });
  });

  it('POST /polls/<id>/votes ilk oyda 201 döndürür, oy değişikliğinde 200 döndürür', () => {
    const svc = new VoteService();
    const id = svc.create('Soru?', ['elma', 'armut']);
    const first = call(svc, 'POST', `/polls/${id}/votes`, { voter: 'Ali', option: 'elma' });
    expect(first.status).toBe(201);
    const change = call(svc, 'POST', `/polls/${id}/votes`, { voter: 'Ali', option: 'armut' });
    expect(change.status).toBe(200);
    expect(change.body).toEqual({ results: { elma: 0, armut: 1 } });
  });

  it('POST /polls/<id>/votes oy değişikliğinde 200 ve güncel { results } döndürür', () => {
    const svc = new VoteService();
    const id = svc.create('Soru?', ['elma', 'armut', 'kiraz']);
    call(svc, 'POST', `/polls/${id}/votes`, { voter: 'Ali', option: 'elma' });
    call(svc, 'POST', `/polls/${id}/votes`, { voter: 'Ayşe', option: 'elma' });
    const res = call(svc, 'POST', `/polls/${id}/votes`, { voter: 'Ali', option: 'kiraz' });
    expect(res.status).toBe(200);
    expect(res.body).toEqual({ results: { elma: 1, armut: 0, kiraz: 1 } });
  });

  it('POST /polls/<id>/votes aynı seçeneğe yeniden oy verirse 200 ve değişmeyen { results } döndürür', () => {
    const svc = new VoteService();
    const id = svc.create('Soru?', ['elma', 'armut']);
    call(svc, 'POST', `/polls/${id}/votes`, { voter: 'Ali', option: 'elma' });
    const res = call(svc, 'POST', `/polls/${id}/votes`, { voter: 'Ali', option: 'elma' });
    expect(res.status).toBe(200);
    expect(res.body).toEqual({ results: { elma: 1, armut: 0 } });
  });

  it('POST /polls/<id>/votes kapalı anket için oy değişikliği 409 döndürür ve sayım değişmez', () => {
    const svc = new VoteService();
    const id = svc.create('Soru?', ['elma', 'armut']);
    call(svc, 'POST', `/polls/${id}/votes`, { voter: 'Ali', option: 'elma' });
    call(svc, 'POST', `/polls/${id}/close`);
    const res = call(svc, 'POST', `/polls/${id}/votes`, { voter: 'Ali', option: 'armut' });
    expect(res.status).toBe(409);
    expect(call(svc, 'GET', `/polls/${id}`).body['results']).toEqual({ elma: 1, armut: 0 });
  });

  it('POST /polls/<id>/votes oy değişikliğinde bilinmeyen seçenek 409 döndürür ve eski oy korunur', () => {
    const svc = new VoteService();
    const id = svc.create('Soru?', ['elma', 'armut']);
    call(svc, 'POST', `/polls/${id}/votes`, { voter: 'Ali', option: 'elma' });
    const res = call(svc, 'POST', `/polls/${id}/votes`, { voter: 'Ali', option: 'kiraz' });
    expect(res.status).toBe(409);
    expect(call(svc, 'GET', `/polls/${id}`).body['results']).toEqual({ elma: 1, armut: 0 });
  });

  it('POST /polls/<id>/votes olmayan anket için 404 döndürür', () => {
    const svc = new VoteService();
    const res = call(svc, 'POST', '/polls/99/votes', { voter: 'Ali', option: 'elma' });
    expect(res.status).toBe(404);
  });

  it('POST /polls/<id>/votes geçersiz oyda 409 döndürür', () => {
    const svc = new VoteService();
    const id = svc.create('Soru?', ['elma', 'armut']);
    expect(call(svc, 'POST', `/polls/${id}/votes`, { voter: 'Ali', option: 'kiraz' }).status).toBe(409);
    expect(call(svc, 'POST', `/polls/${id}/votes`, { voter: '', option: 'elma' }).status).toBe(409);
  });

  it('POST /polls/<id>/votes eksik veya yanlış tipte alanla 409 döndürür', () => {
    const svc = new VoteService();
    const id = svc.create('Soru?', ['elma', 'armut']);
    expect(call(svc, 'POST', `/polls/${id}/votes`, { option: 'elma' }).status).toBe(409);
    expect(call(svc, 'POST', `/polls/${id}/votes`, { voter: 'Ali' }).status).toBe(409);
    expect(call(svc, 'POST', `/polls/${id}/votes`, { voter: 42, option: 'elma' }).status).toBe(409);
    expect(call(svc, 'POST', `/polls/${id}/votes`, { voter: 'Ali', option: ['elma'] }).status).toBe(409);
  });

  it('POST /polls/<id>/close 200 ve { winner } döndürür, oy yoksa winner null', () => {
    const svc = new VoteService();
    const id = svc.create('Soru?', ['elma', 'armut']);
    const res = call(svc, 'POST', `/polls/${id}/close`);
    expect(res.status).toBe(200);
    expect(res.body).toEqual({ winner: null });
  });

  it('POST /polls/<id>/close en çok oy alan seçeneği winner olarak döndürür', () => {
    const svc = new VoteService();
    const id = svc.create('Soru?', ['elma', 'armut']);
    call(svc, 'POST', `/polls/${id}/votes`, { voter: 'Ali', option: 'armut' });
    const res = call(svc, 'POST', `/polls/${id}/close`);
    expect(res.body).toEqual({ winner: 'armut' });
  });

  it('POST /polls/<id>/close olmayan anket için 404 döndürür', () => {
    const svc = new VoteService();
    expect(call(svc, 'POST', '/polls/99/close').status).toBe(404);
  });

  it('POST /polls/<id>/close sonrası oy verme 409 ile reddedilir', () => {
    const svc = new VoteService();
    const id = svc.create('Soru?', ['elma', 'armut']);
    call(svc, 'POST', `/polls/${id}/close`);
    expect(call(svc, 'POST', `/polls/${id}/votes`, { voter: 'Ali', option: 'elma' }).status).toBe(409);
    const view = call(svc, 'GET', `/polls/${id}`);
    expect(view.body['open']).toBe(false);
  });

  it('GET /polls/<id> 200 ile { question, open, results } döndürür', () => {
    const svc = new VoteService();
    const id = svc.create('En iyi meyve?', ['elma', 'armut']);
    svc.vote(id, 'Ali', 'elma');
    const res = call(svc, 'GET', `/polls/${id}`);
    expect(res.status).toBe(200);
    expect(res.body).toEqual({ question: 'En iyi meyve?', open: true, results: { elma: 1, armut: 0 } });
  });

  it('GET /polls/<id> olmayan anket için 404 döndürür', () => {
    const svc = new VoteService();
    expect(call(svc, 'GET', '/polls/99').status).toBe(404);
  });

  it('bilinmeyen yöntem, yol veya sayısal olmayan kimlik 404 döndürür', () => {
    const svc = new VoteService();
    svc.create('Soru?', ['elma', 'armut']);
    expect(call(svc, 'DELETE', '/polls/1').status).toBe(404);
    expect(call(svc, 'GET', '/other').status).toBe(404);
    expect(call(svc, 'GET', '/polls/abc').status).toBe(404);
    expect(call(svc, 'POST', '/polls/abc/votes', { voter: 'Ali', option: 'elma' }).status).toBe(404);
    expect(call(svc, 'POST', '/polls/abc/close').status).toBe(404);
  });

  it('her hata yanıtının gövdesi yalnızca error metin alanı içerir', () => {
    const svc = new VoteService();
    const id = svc.create('Soru?', ['elma', 'armut']);
    const responses = [
      call(svc, 'GET', '/polls/99'),
      call(svc, 'POST', `/polls/${id}/votes`, { voter: 'Ali', option: 'kiraz' }),
      call(svc, 'POST', '/polls', { question: 5, options: ['a', 'b'] }),
      call(svc, 'GET', '/other'),
    ];
    for (const res of responses) {
      expect(Object.keys(res.body)).toEqual(['error']);
      expect(typeof res.body['error']).toBe('string');
    }
  });
});

describe('bitiş zamanı', () => {
  const T0 = Date.parse('2026-06-01T12:00:00Z');
  const END = T0 + 60000;
  const END_ISO = '2026-06-01T12:01:00Z';
  const FAR = T0 + 10 * 365 * 24 * 3600 * 1000;

  it('bitiş zamanı verilen anket bitiş anından önce açık kalır ve bitiş anında kapanır', () => {
    let now = T0;
    const svc = new VoteService(() => now);
    const id = svc.create('Soru?', ['elma', 'armut'], new Date(END));
    expect(svc.isOpen(id)).toBe(true);
    now = END - 1;
    expect(svc.isOpen(id)).toBe(true);
    now = END;
    expect(svc.isOpen(id)).toBe(false);
  });

  it('bitiş zamanı geçtikten sonra isOpen false döndürür', () => {
    let now = T0;
    const svc = new VoteService(() => now);
    const id = svc.create('Soru?', ['elma', 'armut'], new Date(END));
    now = END + 1000;
    expect(svc.isOpen(id)).toBe(false);
  });

  it('bitiş zamanı geçtikten sonra oy RangeError poll is closed ile reddedilir ve sayım değişmez', () => {
    let now = T0;
    const svc = new VoteService(() => now);
    const id = svc.create('Soru?', ['elma', 'armut'], new Date(END));
    expect(svc.vote(id, 'Ali', 'elma')).toBe(true);
    now = END;
    expect(() => svc.vote(id, 'Ayşe', 'armut')).toThrow(new RangeError('poll is closed'));
    expect(svc.results(id)).toEqual({ elma: 1, armut: 0 });
  });

  it('bitiş zamanından önce verilen oy kabul edilir', () => {
    let now = T0;
    const svc = new VoteService(() => now);
    const id = svc.create('Soru?', ['elma', 'armut'], new Date(END));
    now = END - 1;
    expect(svc.vote(id, 'Ali', 'armut')).toBe(true);
    expect(svc.results(id)).toEqual({ elma: 0, armut: 1 });
    now = END;
    expect(() => svc.vote(id, 'Ali', 'elma')).toThrow(new RangeError('poll is closed'));
    expect(svc.results(id)).toEqual({ elma: 0, armut: 1 });
  });

  it('bitiş zamanı verilmeyen anket çok sonra bile açık kalır ve oy kabul eder', () => {
    let now = T0;
    const svc = new VoteService(() => now);
    const id = svc.create('Soru?', ['elma', 'armut']);
    now = FAR;
    expect(svc.isOpen(id)).toBe(true);
    expect(svc.vote(id, 'Ali', 'elma')).toBe(true);
    expect(svc.results(id)).toEqual({ elma: 1, armut: 0 });
  });

  it('bitiş zamanından önce elle kapatılan anket bitiş zamanı geçince de kapalı kalır', () => {
    let now = T0;
    const svc = new VoteService(() => now);
    const id = svc.create('Soru?', ['elma', 'armut'], new Date(END));
    svc.close(id);
    expect(svc.isOpen(id)).toBe(false);
    now = END + 1000;
    expect(svc.isOpen(id)).toBe(false);
    expect(() => svc.vote(id, 'Ali', 'elma')).toThrow(new RangeError('poll is closed'));
  });

  it('bitiş zamanı olan anketler de ardışık kimlik almaya devam eder', () => {
    const svc = new VoteService(() => T0);
    expect(svc.create('Soru 1?', ['a', 'b'])).toBe(1);
    expect(svc.create('Soru 2?', ['a', 'b'], new Date(END))).toBe(2);
    expect(svc.create('Soru 3?', ['a', 'b'])).toBe(3);
  });

  it('POST /polls endsAt ISO metniyle 201 döndürür ve bitiş anından sonra GET open false gösterir', () => {
    let now = T0;
    const svc = new VoteService(() => now);
    const res = call(svc, 'POST', '/polls', { question: 'Soru?', options: ['elma', 'armut'], endsAt: END_ISO });
    expect(res.status).toBe(201);
    expect(res.body).toEqual({ id: 1 });
    expect(call(svc, 'GET', '/polls/1').body['open']).toBe(true);
    now = END;
    expect(call(svc, 'GET', '/polls/1').body['open']).toBe(false);
  });

  it('endsAt ile oluşan anket bitiş anından sonra oy verilince 409 döner ve sayım değişmez', () => {
    let now = T0;
    const svc = new VoteService(() => now);
    call(svc, 'POST', '/polls', { question: 'Soru?', options: ['elma', 'armut'], endsAt: END_ISO });
    const early = call(svc, 'POST', '/polls/1/votes', { voter: 'Ali', option: 'elma' });
    expect(early.status).toBe(201);
    now = END;
    const late = call(svc, 'POST', '/polls/1/votes', { voter: 'Ayşe', option: 'armut' });
    expect(late.status).toBe(409);
    expect(call(svc, 'GET', '/polls/1').body['results']).toEqual({ elma: 1, armut: 0 });
  });

  it('POST /polls endsAt verilmezse anket bitiş zamanı olmadan açık kalır', () => {
    let now = T0;
    const svc = new VoteService(() => now);
    const res = call(svc, 'POST', '/polls', { question: 'Soru?', options: ['elma', 'armut'] });
    expect(res.status).toBe(201);
    now = FAR;
    expect(call(svc, 'GET', '/polls/1').body['open']).toBe(true);
    expect(call(svc, 'POST', '/polls/1/votes', { voter: 'Ali', option: 'elma' }).status).toBe(201);
  });
});
