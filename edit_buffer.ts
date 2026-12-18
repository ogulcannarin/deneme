interface BufferState {
  text: string;
  cursor: number;
}

interface EditStep {
  before: BufferState;
  after: BufferState;
}

type LastKind = 'insert' | 'backspace' | null;

export class EditBuffer {
  private _text: string;
  private _cursor: number;
  private undoStack: EditStep[] = [];
  private redoStack: EditStep[] = [];
  private lastKind: LastKind = null;

  constructor(text: string = '') {
    this._text = text;
    this._cursor = text.length;
  }

  text(): string {
    return this._text;
  }

  cursor(): number {
    return this._cursor;
  }

  private snapshot(): BufferState {
    return { text: this._text, cursor: this._cursor };
  }

  private restore(state: BufferState): void {
    this._text = state.text;
    this._cursor = state.cursor;
  }

  // Records a change. Continues the current group when the previous call was
  // the same kind of grouping operation; otherwise starts a new step.
  private recordChange(before: BufferState, kind: 'insert' | 'backspace'): void {
    const after = this.snapshot();
    this.redoStack = [];
    const top = this.undoStack.length > 0 ? this.undoStack[this.undoStack.length - 1] : undefined;
    if (top !== undefined && this.lastKind === kind && (kind === 'insert' || kind === 'backspace')) {
      top.after = after;
    } else {
      this.undoStack.push({ before, after });
    }
    this.lastKind = kind;
  }

  insert(s: string): void {
    // Any call splits the group unless it continues it (handled below).
    if (s.length === 0) {
      this.lastKind = null;
      return;
    }
    const before = this.snapshot();
    this._text = this._text.slice(0, this._cursor) + s + this._text.slice(this._cursor);
    this._cursor = this._cursor + s.length;
    this.recordChange(before, 'insert');
  }

  backspace(n: number = 1): void {
    const count = Math.max(0, Math.min(Math.floor(n), this._cursor));
    if (count === 0) {
      this.lastKind = null;
      return;
    }
    const before = this.snapshot();
    this._text = this._text.slice(0, this._cursor - count) + this._text.slice(this._cursor);
    this._cursor = this._cursor - count;
    this.recordChange(before, 'backspace');
  }

  moveTo(pos: number): void {
    if (!Number.isInteger(pos) || pos < 0 || pos > this._text.length) {
      throw new RangeError('position out of range');
    }
    this._cursor = pos;
    this.lastKind = null;
  }

  replaceAll(search: string, replacement: string): number {
    if (search.length === 0) {
      throw new RangeError('search must not be empty');
    }
    this.lastKind = null;
    if (search === replacement) {
      return 0;
    }
    const parts = this._text.split(search);
    const count = parts.length - 1;
    if (count === 0) {
      return 0;
    }
    const before = this.snapshot();
    const newText = parts.join(replacement);
    this._text = newText;
    this._cursor = Math.min(this._cursor, newText.length);
    const after = this.snapshot();
    this.redoStack = [];
    this.undoStack.push({ before, after });
    return count;
  }

  undo(): boolean {
    this.lastKind = null;
    const step = this.undoStack.pop();
    if (step === undefined) {
      return false;
    }
    this.restore(step.before);
    this.redoStack.push(step);
    return true;
  }

  redo(): boolean {
    this.lastKind = null;
    const step = this.redoStack.pop();
    if (step === undefined) {
      return false;
    }
    this.restore(step.after);
    this.undoStack.push(step);
    return true;
  }
}
