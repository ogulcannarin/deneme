/**
 * Parses one CSV line into its fields.
 * - Fields are separated by commas.
 * - A field starting with a double quote may contain commas; "" inside it means a single ".
 * - A closing quote must be followed by a comma or the end of the line, otherwise RangeError.
 * - An unclosed quote raises RangeError.
 * - A single trailing \n is ignored.
 */
export function parseLine(line: string): string[] {
  const s: string = line.endsWith("\n") ? line.slice(0, -1) : line;
  const n: number = s.length;
  const fields: string[] = [];
  let i = 0;

  for (;;) {
    let value = "";
    if (i < n && s[i] === '"') {
      i++;
      let closed = false;
      while (i < n) {
        const c: string = s[i];
        if (c === '"') {
          if (i + 1 < n && s[i + 1] === '"') {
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
        throw new RangeError("unterminated quoted field");
      }
      if (i < n && s[i] !== ",") {
        throw new RangeError("unexpected character after closing quote");
      }
    } else {
      while (i < n && s[i] !== ",") {
        value += s[i];
        i++;
      }
    }
    fields.push(value);
    if (i >= n) {
      break;
    }
    // skip the comma
    i++;
  }
  return fields;
}
