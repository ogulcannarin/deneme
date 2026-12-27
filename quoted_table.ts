import { parseLine, formatLine } from "./quoted_line";

/**
 * A table built from CSV text. The first line is the header; later empty
 * lines are skipped; every data row must have as many fields as the header.
 * Fields are parsed with parseLine, which throws RangeError on malformed quotes.
 */
export class Table {
  private readonly header: string[];
  private readonly data: string[][];

  constructor(text: string) {
    const lines = text.split("\n");
    this.header = parseLine(lines[0]);
    const width = this.header.length;
    this.data = [];
    for (let k = 1; k < lines.length; k++) {
      const line = lines[k];
      if (line === "") {
        continue;
      }
      const fields = parseLine(line);
      if (fields.length !== width) {
        throw new RangeError("row field count does not match header");
      }
      this.data.push(fields);
    }
  }

  rows(): number {
    return this.data.length;
  }

  columns(): string[] {
    return this.header.slice();
  }

  column(name: string): string[] {
    const idx = this.header.indexOf(name);
    if (idx < 0) {
      throw new RangeError("no such column: " + name);
    }
    return this.data.map((row) => row[idx]);
  }

  filter(name: string, value: string): string[][] {
    const idx = this.header.indexOf(name);
    if (idx < 0) {
      throw new RangeError("no such column: " + name);
    }
    return this.data
      .filter((row) => row[idx] === value)
      .map((row) => row.slice());
  }

  /**
   * Serializes the table as CSV text: header line, then each data row,
   * joined by newlines, with no trailing newline. Does not modify the table.
   */
  toCsv(): string {
    const lines: string[] = [formatLine(this.header)];
    for (const row of this.data) {
      lines.push(formatLine(row));
    }
    return lines.join("\n");
  }
}
