/**
 * Parses one CSV line with double-quoted fields.
 * - Fields are separated by commas.
 * - Inside a quoted field, "" stands for a single ".
 * - A closing quote must be followed by a comma or the end of the line,
 *   otherwise a RangeError is thrown. An unclosed quote also throws RangeError.
 */
export function parseLine(line: string): string[] {
  const fields: string[] = [];
  const n = line.length;
  let i = 0;
  for (;;) {
    let value = "";
    if (i < n && line[i] === '"') {
      i++;
      let closed = false;
      while (i < n) {
        const c = line[i];
        if (c === '"') {
          if (i + 1 < n && line[i + 1] === '"') {
            value += '"';
            i += 2;
            continue;
          }
          closed = true;
          i++;
          break;
        }
        value += c;
        i++;
      }
      if (!closed) {
        throw new RangeError("unclosed quoted field");
      }
      if (i < n && line[i] !== ",") {
        throw new RangeError("unexpected character after closing quote");
      }
    } else {
      while (i < n && line[i] !== ",") {
        value += line[i];
        i++;
      }
    }
    fields.push(value);
    if (i >= n) {
      break;
    }
    // line[i] is a comma separator
    i++;
  }
  return fields;
}
