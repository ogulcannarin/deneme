import type { Attrs, Rule, Condition } from './flag_rules';
import { ruleApplies } from './flag_rules';

export class FlagError extends Error {
  constructor(message: string) {
    super(message);
    this.name = 'FlagError';
  }
}

export interface FlagDef {
  variants: string[];
  defaultVariant: string;
  rules: Rule[];
}

interface FlagState {
  def: FlagDef;
  enabled: boolean;
  overrides: Map<string, string>;
}

const VALID_OPS: readonly string[] = ['eq', 'neq', 'in', 'gt', 'lt', 'contains'];

function validateCondition(c: Condition): void {
  if (!VALID_OPS.includes(c.op)) {
    throw new FlagError(`invalid op: ${String(c.op)}`);
  }
  if (c.op === 'in' && !Array.isArray(c.value)) {
    throw new FlagError('in condition value must be an array');
  }
}

function copyDef(def: FlagDef): FlagDef {
  return {
    variants: def.variants.slice(),
    defaultVariant: def.defaultVariant,
    rules: def.rules.map((r) => {
      const copied: Rule = {
        conditions: r.conditions.map((c) => ({
          attr: c.attr,
          op: c.op,
          value: Array.isArray(c.value) ? c.value.slice() : c.value,
        })),
        variant: r.variant,
      };
      if (r.rollout !== undefined) {
        copied.rollout = r.rollout;
      }
      return copied;
    }),
  };
}

function validateDef(def: FlagDef): void {
  if (!Array.isArray(def.variants) || def.variants.length === 0) {
    throw new FlagError('variants must be a non-empty array');
  }
  if (new Set(def.variants).size !== def.variants.length) {
    throw new FlagError('variants must not contain duplicates');
  }
  if (!def.variants.includes(def.defaultVariant)) {
    throw new FlagError('defaultVariant must be one of variants');
  }
  for (const rule of def.rules) {
    if (!def.variants.includes(rule.variant)) {
      throw new FlagError(`rule variant not in variants: ${rule.variant}`);
    }
    if (rule.rollout !== undefined) {
      const r = rule.rollout;
      if (!Number.isInteger(r) || r < 0 || r > 100) {
        throw new FlagError('rollout must be an integer between 0 and 100');
      }
    }
    for (const c of rule.conditions) {
      validateCondition(c);
    }
  }
}

export class FlagStore {
  private readonly flags: Map<string, FlagState> = new Map();

  define(key: string, def: FlagDef): void {
    validateDef(def);
    const existing = this.flags.get(key);
    const enabled = existing === undefined ? true : existing.enabled;
    this.flags.set(key, {
      def: copyDef(def),
      enabled,
      overrides: new Map(),
    });
  }

  setEnabled(key: string, on: boolean): void {
    this.get(key).enabled = on;
  }

  setOverride(key: string, userId: string, variant: string | null): void {
    const state = this.get(key);
    if (variant === null) {
      state.overrides.delete(userId);
      return;
    }
    if (!state.def.variants.includes(variant)) {
      throw new FlagError(`unknown variant: ${variant}`);
    }
    state.overrides.set(userId, variant);
  }

  evaluate(
    key: string,
    userId: string,
    attrs: Attrs = {},
  ): { variant: string; reason: 'off' | 'override' | 'rule' | 'default'; ruleIndex?: number } {
    const state = this.get(key);
    if (!state.enabled) {
      return { variant: state.def.defaultVariant, reason: 'off' };
    }
    const ov = state.overrides.get(userId);
    if (ov !== undefined) {
      return { variant: ov, reason: 'override' };
    }
    for (let i = 0; i < state.def.rules.length; i++) {
      const rule = state.def.rules[i];
      if (rule !== undefined && ruleApplies(rule, key, userId, attrs)) {
        return { variant: rule.variant, reason: 'rule', ruleIndex: i };
      }
    }
    return { variant: state.def.defaultVariant, reason: 'default' };
  }

  evaluateAll(userId: string, attrs: Attrs = {}): Record<string, string> {
    const out: Record<string, string> = {};
    for (const key of this.flags.keys()) {
      out[key] = this.evaluate(key, userId, attrs).variant;
    }
    return out;
  }

  private get(key: string): FlagState {
    const state = this.flags.get(key);
    if (state === undefined) {
      throw new FlagError(`unknown flag: ${key}`);
    }
    return state;
  }
}
