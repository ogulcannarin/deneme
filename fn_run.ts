import { parse } from './fn_parser';
import { typeOf } from './fn_types';
import { evaluate, format } from './fn_eval';

export function run(source: string, maxSteps?: number): { type: string; value: string } {
  const expr = parse(source);
  const type = typeOf(expr);
  const v = evaluate(expr, maxSteps);
  return { type, value: format(v) };
}
