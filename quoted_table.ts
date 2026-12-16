import { parseLine } from "./quoted_line";

/**
 * A table built from CSV text. The first line is the header; later empty
 * lines are skipped; every data row must have as many fields as the header.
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

  column(name: string): string[] {
    const idx = this.header.indexOf(name);
    if (idx < 0) {
      throw new RangeError("no such column: " + name);
    }
    return this.data.map((row) => row[idx]);
  }
}
