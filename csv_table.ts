import { parseLine } from "./csv_line";

/**
 * A CSV table: the first non-blank line is the header, the following
 * non-blank lines are data rows. Every data row must have as many fields
 * as the header, otherwise RangeError is thrown.
 */
export class Table {
  private readonly header: string[];
  private readonly data: string[][];

  constructor(text: string) {
    const lines: string[] = text.split("\n").filter((l: string): boolean => l.trim() !== "");
    if (lines.length === 0) {
      this.header = [];
      this.data = [];
      return;
    }
    this.header = parseLine(lines[0]);
    const rows: string[][] = [];
    for (let k = 1; k < lines.length; k++) {
      const fields: string[] = parseLine(lines[k]);
      if (fields.length !== this.header.length) {
        throw new RangeError("row field count differs from header");
      }
      rows.push(fields);
    }
    this.data = rows;
  }

  rows(): number {
    return this.data.length;
  }

  column(name: string): string[] {
    const idx: number = this.header.indexOf(name);
    if (idx < 0) {
      throw new RangeError("no such column: " + name);
    }
    return this.data.map((r: string[]): string => r[idx]);
  }
}
