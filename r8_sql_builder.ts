/**
 * Builds a parameterized PostgreSQL INSERT statement text and its values array.
 * Does not connect to any database and does not execute anything.
 */

function quoteIdent(name: string): string {
  return '"' + name.split('"').join('""') + '"';
}

export function buildInsert(
  table: string,
  row: Record<string, unknown>
): { text: string; values: unknown[] } {
  const keys: string[] = Object.keys(row);
  if (keys.length === 0) {
    throw new Error('buildInsert: row must have at least one column');
  }

  const columns: string[] = keys.map((k) => quoteIdent(k));
  const placeholders: string[] = keys.map((_, i) => '$' + String(i + 1));
  const values: unknown[] = keys.map((k) => row[k]);

  const text =
    'INSERT INTO ' +
    quoteIdent(table) +
    ' (' +
    columns.join(', ') +
    ') VALUES (' +
    placeholders.join(', ') +
    ')';

  return { text, values };
}
