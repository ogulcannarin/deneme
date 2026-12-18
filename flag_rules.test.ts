import { describe, it, expect } from 'vitest';
import { bucket, matches, ruleApplies } from './flag_rules';
import type { Attrs, Condition, Rule } from './flag_rules';
import { FlagStore, FlagError } from './flag_store';
import type { FlagDef } from './flag_store';

function fnv(s: string): number {
  let h = 0x811c9dc5;
  for (let i = 0; i < s.length; i++) {
    h = Math.imul(h ^ s.charCodeAt(i), 0x01000193) >>> 0;
  }
  return h % 100;
}

function def(rules: Rule[] = [], variants: string[] = ['a', 'b', 'c']): FlagDef {
  return { variants, defaultVariant: 'a', rules };
}

function cond(attr: string, op: Condition['op'], value: Condition['value']): Condition {
  return { attr, op, value };
}

describe('bucket', () => {
  it('bucket(new-checkout, u1) 76 dondurur', () => {
    expect(bucket('new-checkout', 'u1')).toBe(76);
  });

  it('bucket sonucu her girdi icin 0 ile 99 arasinda tam sayidir', () => {
    const keys = ['a', 'new-checkout', 'x', 'promo', 'dark-mode'];
    const users = ['u1', 'u2', '', 'kullanici-42', 'zz'];
    for (const k of keys) {
      for (const u of users) {
        const b = bucket(k, u);
        expect(Number.isInteger(b)).toBe(true);
        expect(b >= 0 && b <= 99).toBe(true);
      }
    }
  });

  it('bucket metni UTF-16 kod birimleri uzerinde FNV-1a ile hesaplar (yerel hesapla karsilastirma, kod birimi bazli emoji dahil)', () => {
    expect(bucket('flag', '\u{1F600}')).toBe(fnv('flag:\u{1F600}'));
    expect(bucket('k', 'ab')).toBe(fnv('k:ab'));
    expect(bucket('new-checkout', 'u2')).toBe(fnv('new-checkout:u2'));
  });
});

describe('matches', () => {
  it('oznitelik yoksa eq, in, gt ve contains icin matches false dondurur', () => {
    const attrs: Attrs = {};
    expect(matches(cond('plan', 'eq', 'pro'), attrs)).toBe(false);
    expect(matches(cond('plan', 'in', ['pro']), attrs)).toBe(false);
    expect(matches(cond('age', 'gt', 1), attrs)).toBe(false);
    expect(matches(cond('city', 'contains', 'is'), attrs)).toBe(false);
  });

  it('eq: oznitelik degeri kosul degerine esitse true, esit degilse false', () => {
    expect(matches(cond('plan', 'eq', 'pro'), { plan: 'pro' })).toBe(true);
    expect(matches(cond('plan', 'eq', 'pro'), { plan: 'free' })).toBe(false);
    expect(matches(cond('n', 'eq', 3), { n: 3 })).toBe(true);
  });

  it('eq: sayi 3 ile metin 3 esit sayilmaz', () => {
    expect(matches(cond('n', 'eq', 3), { n: '3' })).toBe(false);
  });

  it('neq: degerler farkliysa true, ayniysa false', () => {
    expect(matches(cond('plan', 'neq', 'pro'), { plan: 'free' })).toBe(true);
    expect(matches(cond('plan', 'neq', 'pro'), { plan: 'pro' })).toBe(false);
  });

  it('in: oznitelik degeri dizideyse true, degilse false', () => {
    expect(matches(cond('country', 'in', ['tr', 'de']), { country: 'de' })).toBe(true);
    expect(matches(cond('country', 'in', ['tr', 'de']), { country: 'fr' })).toBe(false);
  });

  it('in: karsilastirma kati esitlikle yapilir (1 ile metin 1 eslesmez)', () => {
    expect(matches(cond('n', 'in', [1, 2]), { n: '1' })).toBe(false);
    expect(matches(cond('n', 'in', [1, 2]), { n: 1 })).toBe(true);
  });

  it('gt: oznitelik kosul degerinden buyukse true, esitse false', () => {
    expect(matches(cond('age', 'gt', 18), { age: 19 })).toBe(true);
    expect(matches(cond('age', 'gt', 18), { age: 18 })).toBe(false);
  });

  it('lt: oznitelik kosul degerinden kucukse true, esitse false', () => {
    expect(matches(cond('age', 'lt', 18), { age: 17 })).toBe(true);
    expect(matches(cond('age', 'lt', 18), { age: 18 })).toBe(false);
  });

  it('gt ve lt: metin oznitelik veya metin kosul degeriyle false dondurur', () => {
    expect(matches(cond('age', 'gt', 18), { age: '19' })).toBe(false);
    expect(matches(cond('age', 'gt', '18'), { age: 19 })).toBe(false);
    expect(matches(cond('age', 'lt', 18), { age: '17' })).toBe(false);
    expect(matches(cond('age', 'lt', '18'), { age: 17 })).toBe(false);
  });

  it('contains: oznitelik degeri kosul metnini iceriyorsa true, ters yonde false', () => {
    expect(matches(cond('city', 'contains', 'ist'), { city: 'istanbul' })).toBe(true);
    expect(matches(cond('city', 'contains', 'istanbul'), { city: 'ist' })).toBe(false);
  });

  it('contains: oznitelik sayiysa veya kosul degeri metin degilse false', () => {
    expect(matches(cond('n', 'contains', '1'), { n: 12 })).toBe(false);
    expect(matches(cond('s', 'contains', 5), { s: 'abc5' })).toBe(false);
  });

  it('bilinmeyen op icin matches false dondurur', () => {
    const bad: Condition = { attr: 'a', op: 'like' as unknown as Condition['op'], value: 'a' };
    expect(matches(bad, { a: 'a' })).toBe(false);
  });
});

describe('ruleApplies', () => {
  it('bos kosul listesi ve rollout yoksa kural uygulanir', () => {
    expect(ruleApplies({ conditions: [], variant: 'b' }, 'new-checkout', 'u1', {})).toBe(true);
  });

  it('kosullardan biri saglanmazsa kural uygulanmaz', () => {
    const rule: Rule = {
      conditions: [cond('plan', 'eq', 'pro'), cond('age', 'gt', 18)],
      variant: 'b',
    };
    expect(ruleApplies(rule, 'new-checkout', 'u1', { plan: 'pro', age: 10 })).toBe(false);
    expect(ruleApplies(rule, 'new-checkout', 'u1', { plan: 'pro', age: 30 })).toBe(true);
  });

  it('rollout 76 iken u1 (kova 76) icin kural uygulanmaz', () => {
    expect(ruleApplies({ conditions: [], variant: 'b', rollout: 76 }, 'new-checkout', 'u1', {})).toBe(false);
  });

  it('rollout 77 iken u1 (kova 76) icin kural uygulanir', () => {
    expect(ruleApplies({ conditions: [], variant: 'b', rollout: 77 }, 'new-checkout', 'u1', {})).toBe(true);
  });

  it('rollout 0 hicbir kullanici icin kurali uygulamaz', () => {
    expect(ruleApplies({ conditions: [], variant: 'b', rollout: 0 }, 'new-checkout', 'u1', {})).toBe(false);
  });

  it('rollout 100 her kullanici icin kurali uygular', () => {
    const rule: Rule = { conditions: [], variant: 'b', rollout: 100 };
    for (const u of ['u1', 'u2', 'u3']) {
      expect(ruleApplies(rule, 'new-checkout', u, {})).toBe(true);
    }
  });
});

describe('FlagError ve define dogrulamasi', () => {
  it('FlagError Error sinifindan tureyerek mesajini tutar', () => {
    const e = new FlagError('boom');
    expect(e).toBeInstanceOf(Error);
    expect(e).toBeInstanceOf(FlagError);
    expect(e.message).toBe('boom');
  });

  it('bos variants ile define FlagError firlatir', () => {
    expect(() => new FlagStore().define('f', def([], []))).toThrow(FlagError);
  });

  it('tekrarli variants ile define FlagError firlatir', () => {
    expect(() => new FlagStore().define('f', def([], ['a', 'b', 'a']))).toThrow(FlagError);
  });

  it('defaultVariant variants icinde degilse define FlagError firlatir', () => {
    expect(() => new FlagStore().define('f', { variants: ['a', 'b'], defaultVariant: 'z', rules: [] })).toThrow(FlagError);
  });

  it('kuralin variant degeri variants icinde degilse define FlagError firlatir', () => {
    expect(() => new FlagStore().define('f', def([{ conditions: [], variant: 'zz' }]))).toThrow(FlagError);
  });

  it('rollout 101 ile define FlagError firlatir', () => {
    expect(() => new FlagStore().define('f', def([{ conditions: [], variant: 'b', rollout: 101 }]))).toThrow(FlagError);
  });

  it('rollout -1 ile define FlagError firlatir', () => {
    expect(() => new FlagStore().define('f', def([{ conditions: [], variant: 'b', rollout: -1 }]))).toThrow(FlagError);
  });

  it('rollout 1.5 ile define FlagError firlatir', () => {
    expect(() => new FlagStore().define('f', def([{ conditions: [], variant: 'b', rollout: 1.5 }]))).toThrow(FlagError);
  });

  it('rollout 0 ve 100 kabul edilir ve define hata firlatmaz', () => {
    expect(() => new FlagStore().define('f', def([{ conditions: [], variant: 'b', rollout: 0 }]))).not.toThrow();
    expect(() => new FlagStore().define('f', def([{ conditions: [], variant: 'b', rollout: 100 }]))).not.toThrow();
  });

  it('gecersiz op ile define FlagError firlatir', () => {
    const bad: Condition = { attr: 'a', op: 'like' as unknown as Condition['op'], value: 'x' };
    expect(() => new FlagStore().define('f', def([{ conditions: [bad], variant: 'b' }]))).toThrow(FlagError);
  });

  it('in kosulunda value dizi degilse define FlagError firlatir', () => {
    expect(() => new FlagStore().define('f', def([{ conditions: [cond('c', 'in', 'tr')], variant: 'b' }]))).toThrow(FlagError);
  });
});

describe('FlagStore degerlendirme', () => {
  it('yeni tanimlanan bayrak acik baslar: kuralsiz degerlendirme default nedeniyle doner', () => {
    const s = new FlagStore();
    s.define('f', def());
    expect(s.evaluate('f', 'u1')).toEqual({ variant: 'a', reason: 'default' });
  });

  it('setEnabled(false) bayragi kapatir: varsayilan ve neden off, kural eslese bile', () => {
    const s = new FlagStore();
    s.define('f', def([{ conditions: [], variant: 'b' }]));
    s.setEnabled('f', false);
    expect(s.evaluate('f', 'u1')).toEqual({ variant: 'a', reason: 'off' });
  });

  it('setEnabled(true) kapatilmis bayragi yeniden acar', () => {
    const s = new FlagStore();
    s.define('f', def([{ conditions: [], variant: 'b' }]));
    s.setEnabled('f', false);
    s.setEnabled('f', true);
    expect(s.evaluate('f', 'u1')).toEqual({ variant: 'b', reason: 'rule', ruleIndex: 0 });
  });

  it('gecersiz kilma varsa neden override ile o varyant doner, kural eslese bile', () => {
    const s = new FlagStore();
    s.define('f', def([{ conditions: [], variant: 'b' }]));
    s.setOverride('f', 'u1', 'c');
    expect(s.evaluate('f', 'u1')).toEqual({ variant: 'c', reason: 'override' });
  });

  it('setOverride null ile kullanicinin gecersiz kilmasi kaldirilir', () => {
    const s = new FlagStore();
    s.define('f', def([{ conditions: [], variant: 'b' }]));
    s.setOverride('f', 'u1', 'c');
    s.setOverride('f', 'u1', null);
    expect(s.evaluate('f', 'u1')).toEqual({ variant: 'b', reason: 'rule', ruleIndex: 0 });
  });

  it('olmayan varyant icin setOverride FlagError firlatir', () => {
    const s = new FlagStore();
    s.define('f', def());
    expect(() => s.setOverride('f', 'u1', 'zz')).toThrow(FlagError);
  });

  it('ilk uygulanabilir kuralin varyanti ve 0 tabanli ruleIndex doner', () => {
    const s = new FlagStore();
    s.define('f', def([
      { conditions: [cond('plan', 'eq', 'pro')], variant: 'b' },
      { conditions: [], variant: 'c' },
    ]));
    expect(s.evaluate('f', 'u1', { plan: 'pro' })).toEqual({ variant: 'b', reason: 'rule', ruleIndex: 0 });
  });

  it('ilk kural uygulanmazsa sonraki uygulanabilir kuralin indeksi doner', () => {
    const s = new FlagStore();
    s.define('f', def([
      { conditions: [cond('plan', 'eq', 'pro')], variant: 'b' },
      { conditions: [], variant: 'c' },
    ]));
    expect(s.evaluate('f', 'u1', { plan: 'free' })).toEqual({ variant: 'c', reason: 'rule', ruleIndex: 1 });
  });

  it('hicbir kural uygulanmazsa varsayilan varyant neden default ile doner', () => {
    const s = new FlagStore();
    s.define('f', def([{ conditions: [cond('plan', 'eq', 'pro')], variant: 'b' }]));
    expect(s.evaluate('f', 'u1', {})).toEqual({ variant: 'a', reason: 'default' });
  });

  it('evaluate attrs verilmezse bos nesne kabul edilir: bos kosullu kural uygulanir', () => {
    const s = new FlagStore();
    s.define('f', def([{ conditions: [], variant: 'b' }]));
    expect(s.evaluate('f', 'u1')).toEqual({ variant: 'b', reason: 'rule', ruleIndex: 0 });
  });

  it('evaluate kuralin rollout degerini kullanir: new-checkout icin u1 rollout 76 ile uygulanmaz, 77 ile uygulanir', () => {
    const s1 = new FlagStore();
    s1.define('new-checkout', def([{ conditions: [], variant: 'b', rollout: 76 }]));
    expect(s1.evaluate('new-checkout', 'u1')).toEqual({ variant: 'a', reason: 'default' });
    const s2 = new FlagStore();
    s2.define('new-checkout', def([{ conditions: [], variant: 'b', rollout: 77 }]));
    expect(s2.evaluate('new-checkout', 'u1')).toEqual({ variant: 'b', reason: 'rule', ruleIndex: 0 });
  });

  it('yeniden tanimlama tanimi degistirir: yeni varsayilan doner', () => {
    const s = new FlagStore();
    s.define('f', def());
    s.define('f', { variants: ['a', 'b'], defaultVariant: 'b', rules: [] });
    expect(s.evaluate('f', 'u1')).toEqual({ variant: 'b', reason: 'default' });
  });

  it('yeniden tanimlama acik/kapali durumunu korur: kapaliyken kapali kalir', () => {
    const s = new FlagStore();
    s.define('f', def());
    s.setEnabled('f', false);
    s.define('f', def());
    expect(s.evaluate('f', 'u1')).toEqual({ variant: 'a', reason: 'off' });
  });

  it('yeniden tanimlama kullanici gecersiz kilmalarini siler', () => {
    const s = new FlagStore();
    s.define('f', def());
    s.setOverride('f', 'u1', 'c');
    s.define('f', def());
    expect(s.evaluate('f', 'u1')).toEqual({ variant: 'a', reason: 'default' });
  });

  it('evaluateAll her tanimli bayragin degerlendirilmis varyantini dondurur', () => {
    const s = new FlagStore();
    s.define('x', def([{ conditions: [], variant: 'b' }]));
    s.define('y', def());
    expect(s.evaluateAll('u1')).toEqual({ x: 'b', y: 'a' });
  });

  it('evaluateAll attrs verilmezse bos nesneyle degerlendirir', () => {
    const s = new FlagStore();
    s.define('x', def([{ conditions: [], variant: 'b' }]));
    expect(s.evaluateAll('u1')).toEqual({ x: 'b' });
  });

  it('evaluateAll kapali bayrak icin varsayilan varyanti dondurur', () => {
    const s = new FlagStore();
    s.define('x', def([{ conditions: [], variant: 'b' }]));
    s.setEnabled('x', false);
    expect(s.evaluateAll('u1')).toEqual({ x: 'a' });
  });

  it('tanimsiz anahtarda setEnabled, setOverride ve evaluate FlagError firlatir', () => {
    const s = new FlagStore();
    expect(() => s.setEnabled('nope', true)).toThrow(FlagError);
    expect(() => s.setOverride('nope', 'u1', 'a')).toThrow(FlagError);
    expect(() => s.evaluate('nope', 'u1')).toThrow(FlagError);
  });
});
