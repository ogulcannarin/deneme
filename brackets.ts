const OPENERS: ReadonlySet<string> = new Set(['(', '[', '{']);
const MATCH: Readonly<Record<string, string>> = { ')': '(', ']': '[', '}': '{' };

/**
 * Returns true when every (), [] and {} in `text` is closed by the matching
 * bracket type in the correct nesting order. Other characters are ignored.
 * Uses an explicit stack, so deep nesting does not recurse.
 */
export function isBalanced(text: string): boolean {
  const stack: string[] = [];
  for (const ch of text) {
    if (OPENERS.has(ch)) {
      stack.push(ch);
    } else if (ch in MATCH) {
      if (stack.length === 0) {
        return false;
      }
      const top = stack.pop();
      if (top !== MATCH[ch]) {
        return false;
      }
    }
  }
  return stack.length === 0;
}
