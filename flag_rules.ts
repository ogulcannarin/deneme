export type Attrs = Record<string, string | number>;

export interface Condition {
  attr: string;
  op: 'eq' | 'neq' | 'in' | 'gt' | 'lt' | 'contains';
  value: string | number | (string | number)[];
}

export interface Rule {
  conditions: Condition[];
  variant: string;
  rollout?: number;
}

/**
 * 32-bit FNV-1a over the UTF-16 code units of `${flagKey}:${userId}`, mod 100.
 */
export function bucket(flagKey: string, userId: string): number {
  const text = `${flagKey}:${userId}`;
  let h = 0x811c9dc5;
  for (let i = 0; i < text.length; i++) {
    const c = text.charCodeAt(i);
    h = Math.imul(h ^ c, 0x01000193) >>> 0;
  }
  return h % 100;
}

export function matches(cond: Condition, attrs: Attrs): boolean {
  if (!Object.hasOwn(attrs, cond.attr)) {
    return false;
  }
  const val = attrs[cond.attr];
  if (val === undefined) {
    return false;
  }
  switch (cond.op) {
    case 'eq':
      return val === cond.value;
    case 'neq':
      return val !== cond.value;
    case 'in': {
      const list = cond.value;
      if (!Array.isArray(list)) {
        return false;
      }
      return list.some((v) => v === val);
    }
    case 'gt':
      return typeof val === 'number' && typeof cond.value === 'number' && val > cond.value;
    case 'lt':
      return typeof val === 'number' && typeof cond.value === 'number' && val < cond.value;
    case 'contains':
      return typeof val === 'string' && typeof cond.value === 'string' && val.includes(cond.value);
    default:
      return false;
  }
}

export function ruleApplies(rule: Rule, flagKey: string, userId: string, attrs: Attrs): boolean {
  const condsOk = rule.conditions.every((c) => matches(c, attrs));
  if (!condsOk) {
    return false;
  }
  if (rule.rollout === undefined) {
    return true;
  }
  return bucket(flagKey, userId) < rule.rollout;
}
