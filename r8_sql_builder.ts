/**
 * Builds a parameterized PostgreSQL INSERT statement text and its value list.
 * Does not connect to any database and does not execute anything.
 */
export function buildInsert(
  table: string,
  row: Record<string, unknown>
): { text: string; values: unknown[] } {
  const columns: string[] = Object.keys(row);
  if (columns.length === 0) {
    throw new Error("buildInsert: row has no columns");
  }

  const quoteIdent = (name: string): string =>
    '"' + name.split('"').join('""') + '"';

  const columnList = columns.map(quoteIdent).join(", ");
  const placeholders = columns.map((_, i) => "$" + String(i + 1)).join(", ");
  const values: unknown[] = columns.map((c) => row[c]);

  const text =
    "INSERT INTO " +
    quoteIdent(table) +
    " (" +
    columnList +
    ") VALUES (" +
    placeholders +
    ")";

  return { text, values };
}
