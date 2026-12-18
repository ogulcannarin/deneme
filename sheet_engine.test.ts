import { describe, it, expect } from 'vitest';
import { RefError, parseRef, formatRef, expandRange } from './sheet_refs';
import { Sheet } from './sheet_engine';

describe('addresses', () => {
  it('RefError instances are Error objects and RefError instances', () => {
    const e = new RefError('bad');
    expect(e).toBeInstanceOf(Error);
    expect(e).toBeInstanceOf(RefError);
  });

  it('parseRef maps B12 to col 1 and row 11, both 0-based', () => {
    expect(parseRef('B12')).toEqual({ col: 1, row: 11 });
  });

  it('parseRef maps A1 to col 0 and Z1 to col 25', () => {
    expect(parseRef('A1')).toEqual({ col: 0, row: 0 });
    expect(parseRef('Z1')).toEqual({ col: 25, row: 0 });
  });

  it('parseRef maps AA1 to col 26 and AB1 to col 27', () => {
    expect(parseRef('AA1')).toEqual({ col: 26, row: 0 });
    expect(parseRef('AB1')).toEqual({ col: 27, row: 0 });
  });

  it('parseRef rejects lower-case letters, empty text, a missing letter or digit part, and a non-integer row with RefError', () => {
    const bad = ['b1', 'a1', '', '1', 'A', 'A-1', 'A1.5', 'AB12X', '1A', 'A 1'];
    for (const b of bad) {
      expect(() => parseRef(b)).toThrow(RefError);
    }
  });

  it('parseRef rejects row 0 and a row with a leading zero with RefError', () => {
    expect(() => parseRef('A0')).toThrow(RefError);
    expect(() => parseRef('A01')).toThrow(RefError);
  });

  it('formatRef maps col 1 row 11 to B12 and col 0 row 0 to A1', () => {
    expect(formatRef(1, 11)).toBe('B12');
    expect(formatRef(0, 0)).toBe('A1');
  });

  it('formatRef maps col 25 to Z, col 26 to AA and col 701 to ZZ', () => {
    expect(formatRef(25, 0)).toBe('Z1');
    expect(formatRef(26, 0)).toBe('AA1');
    expect(formatRef(701, 0)).toBe('ZZ1');
  });

  it('formatRef rejects a negative or non-integer col or row with RefError', () => {
    expect(() => formatRef(-1, 0)).toThrow(RefError);
    expect(() => formatRef(0, -1)).toThrow(RefError);
    expect(() => formatRef(1.5, 0)).toThrow(RefError);
    expect(() => formatRef(0, 2.5)).toThrow(RefError);
  });

  it('parseRef and formatRef are inverse for columns 0 to 1000 and rows 0 to 20', () => {
    for (let c = 0; c <= 1000; c++) {
      for (let r = 0; r <= 20; r++) {
        expect(parseRef(formatRef(c, r))).toEqual({ col: c, row: r });
      }
    }
  });

  it('expandRange of A1:B2 lists A1, B1, A2, B2 in that order', () => {
    expect(expandRange('A1:B2')).toEqual(['A1', 'B1', 'A2', 'B2']);
  });

  it('expandRange of B2:A1 gives the same list as A1:B2', () => {
    expect(expandRange('B2:A1')).toEqual(['A1', 'B1', 'A2', 'B2']);
  });

  it('expandRange of A1:A1 gives only A1', () => {
    expect(expandRange('A1:A1')).toEqual(['A1']);
  });

  it('expandRange rejects a malformed or non-range text with RefError', () => {
    const bad = ['A1', 'A1:', ':B2', 'A1:B2:C3', 'a1:b2', 'A0:B2'];
    for (const b of bad) {
      expect(() => expandRange(b)).toThrow(RefError);
    }
  });
});

describe('sheet values', () => {
  it('a new sheet reads an empty cell as 0', () => {
    const s = new Sheet();
    expect(s.get('A1')).toBe(0);
  });

  it('a numeric raw value reads back as that number, including 0 and negative values', () => {
    const s = new Sheet();
    s.set('A1', '2.5');
    s.set('A2', '0');
    s.set('A3', '-3');
    expect(s.get('A1')).toBe(2.5);
    expect(s.get('A2')).toBe(0);
    expect(s.get('A3')).toBe(-3);
  });

  it('a raw value in exponent form such as 1e3 reads back as 1000', () => {
    const s = new Sheet();
    s.set('A1', '1e3');
    expect(s.get('A1')).toBe(1000);
  });

  it('a numeric raw value with surrounding spaces reads back as the trimmed number', () => {
    const s = new Sheet();
    s.set('A1', ' 42 ');
    expect(s.get('A1')).toBe(42);
  });

  it('set with an empty raw value clears the cell so it reads back as 0', () => {
    const s = new Sheet();
    s.set('A1', '5');
    s.set('A1', '');
    expect(s.get('A1')).toBe(0);
  });

  it('a raw value of only spaces is stored as text and reads back as the same spaces', () => {
    const s = new Sheet();
    s.set('A1', ' ');
    expect(s.get('A1')).toBe(' ');
  });

  it('a plain text raw value reads back unchanged, including its spaces', () => {
    const s = new Sheet();
    s.set('A1', 'hello');
    s.set('A2', ' hi ');
    expect(s.get('A1')).toBe('hello');
    expect(s.get('A2')).toBe(' hi ');
  });

  it('set with a bad address throws RefError', () => {
    const s = new Sheet();
    expect(() => s.set('1A', 'x')).toThrow(RefError);
    expect(() => s.set('a1', 'x')).toThrow(RefError);
  });

  it('get with a bad address throws RefError', () => {
    const s = new Sheet();
    expect(() => s.get('a1')).toThrow(RefError);
    expect(() => s.get('A0')).toThrow(RefError);
  });

  it('set replaces the previous raw value of the cell', () => {
    const s = new Sheet();
    s.set('A1', '1');
    s.set('A1', 'x');
    expect(s.get('A1')).toBe('x');
  });

  it('a multi-letter address such as AA1 is stored and read like any other cell', () => {
    const s = new Sheet();
    s.set('AA1', '7');
    s.set('B1', '=AA1+1');
    expect(s.get('AA1')).toBe(7);
    expect(s.get('B1')).toBe(8);
  });
});

describe('formulas', () => {
  it('the example A1=2, A2=A1*3+1, B1=SUM(A1:A2, 10)/2 gives 9.5 for B1', () => {
    const s = new Sheet();
    s.set('A1', '2');
    s.set('A2', '=A1*3+1');
    s.set('B1', '=SUM(A1:A2, 10) / 2');
    expect(s.get('B1')).toBe(9.5);
  });

  it('multiplication binds tighter than addition: =2+3*4 is 14', () => {
    const s = new Sheet();
    s.set('A1', '=2+3*4');
    expect(s.get('A1')).toBe(14);
  });

  it('parentheses override precedence: =(2+3)*4 is 20', () => {
    const s = new Sheet();
    s.set('A1', '=(2+3)*4');
    expect(s.get('A1')).toBe(20);
  });

  it('binary minus and division are left-associative: =10-4-3 is 3 and =12/4/3 is 1', () => {
    const s = new Sheet();
    s.set('A1', '=10-4-3');
    s.set('A2', '=12/4/3');
    expect(s.get('A1')).toBe(3);
    expect(s.get('A2')).toBe(1);
  });

  it('unary minus applies to the following term: =-2*3 is -6 and =-(1+1) is -2', () => {
    const s = new Sheet();
    s.set('A1', '=-2*3');
    s.set('A2', '=-(1+1)');
    expect(s.get('A1')).toBe(-6);
    expect(s.get('A2')).toBe(-2);
  });

  it('a formula may refer to cells that hold formulas: A3 =A2*2 with A2 =A1*3+1 and A1 2 gives 14', () => {
    const s = new Sheet();
    s.set('A1', '2');
    s.set('A2', '=A1*3+1');
    s.set('A3', '=A2*2');
    expect(s.get('A3')).toBe(14);
  });

  it('a directly named empty cell in a formula counts as 0', () => {
    const s = new Sheet();
    s.set('B1', '=A1+1');
    expect(s.get('B1')).toBe(1);
    expect(s.get('A1')).toBe(0);
  });

  it('SUM, MIN and MAX of plain numbers: =SUM(1,2,3) is 6, =MIN(4,2,8) is 2, =MAX(4,2,8) is 8', () => {
    const s = new Sheet();
    s.set('A1', '=SUM(1,2,3)');
    s.set('A2', '=MIN(4,2,8)');
    s.set('A3', '=MAX(4,2,8)');
    expect(s.get('A1')).toBe(6);
    expect(s.get('A2')).toBe(2);
    expect(s.get('A3')).toBe(8);
  });

  it('SUM, MIN and MAX accept a range argument over several rows and columns', () => {
    const s = new Sheet();
    s.set('A1', '1');
    s.set('B1', '2');
    s.set('A2', '3');
    s.set('B2', '4');
    s.set('C1', '=SUM(A1:B2)');
    s.set('C2', '=MIN(B2:A1)');
    s.set('C3', '=MAX(A1:B2)');
    expect(s.get('C1')).toBe(10);
    expect(s.get('C2')).toBe(1);
    expect(s.get('C3')).toBe(4);
  });

  it('a range argument sums formula cells by their computed values', () => {
    const s = new Sheet();
    s.set('A1', '2');
    s.set('A2', '=A1*3+1');
    s.set('C1', '=SUM(A1:A2)');
    expect(s.get('C1')).toBe(9);
  });

  it('ranges skip empty cells: SUM, MIN and MAX of a range with only one number give that number', () => {
    const s = new Sheet();
    s.set('A2', '5');
    s.set('B1', '=SUM(A1:A3)');
    s.set('B2', '=MIN(A1:A3)');
    s.set('B3', '=MAX(A1:A3)');
    expect(s.get('B1')).toBe(5);
    expect(s.get('B2')).toBe(5);
    expect(s.get('B3')).toBe(5);
  });

  it('MIN and MAX over a range with no filled cells give 0', () => {
    const s = new Sheet();
    s.set('C1', '=MIN(D1:D3)');
    s.set('C2', '=MAX(D1:D3)');
    expect(s.get('C1')).toBe(0);
    expect(s.get('C2')).toBe(0);
  });

  it('a malformed formula such as =1+, =(1+2, =1 2, =SUM(), =Q or = reads back as #PARSE', () => {
    const s = new Sheet();
    const cases = ['=1+', '=(1+2', '=1 2', '=SUM()', '=Q', '='];
    for (let i = 0; i < cases.length; i++) {
      const ref = 'A' + String(i + 1);
      s.set(ref, cases[i]);
      expect(s.get(ref)).toBe('#PARSE');
    }
  });

  it('a formula with a bad reference such as =A0 or =a1 reads back as #PARSE', () => {
    const s = new Sheet();
    s.set('A1', '=A0');
    s.set('A2', '=a1');
    expect(s.get('A1')).toBe('#PARSE');
    expect(s.get('A2')).toBe('#PARSE');
  });

  it('division by zero gives #DIV0, including division by an empty cell', () => {
    const s = new Sheet();
    s.set('A1', '=1/0');
    s.set('A2', '=5/B1');
    expect(s.get('A1')).toBe('#DIV0');
    expect(s.get('A2')).toBe('#DIV0');
  });

  it('text used in arithmetic gives #VALUE: A1+1, 2*A1 and -A1 with text in A1', () => {
    const s = new Sheet();
    s.set('A1', 'hello');
    s.set('B1', '=A1+1');
    s.set('B2', '=2*A1');
    s.set('B3', '=-A1');
    expect(s.get('B1')).toBe('#VALUE');
    expect(s.get('B2')).toBe('#VALUE');
    expect(s.get('B3')).toBe('#VALUE');
  });

  it('text passed directly as a SUM or MIN argument gives #VALUE', () => {
    const s = new Sheet();
    s.set('A1', 'hello');
    s.set('B1', '=SUM(A1)');
    s.set('B2', '=MIN(A1,1)');
    expect(s.get('B1')).toBe('#VALUE');
    expect(s.get('B2')).toBe('#VALUE');
  });

  it('text inside a range gives #VALUE for SUM, MIN and MAX', () => {
    const s = new Sheet();
    s.set('A1', 'x');
    s.set('A2', '5');
    s.set('B1', '=SUM(A1:A2)');
    s.set('B2', '=MIN(A1:A2)');
    s.set('B3', '=MAX(A1:A2)');
    expect(s.get('B1')).toBe('#VALUE');
    expect(s.get('B2')).toBe('#VALUE');
    expect(s.get('B3')).toBe('#VALUE');
  });

  it('a reference to a cell holding an error gives that same error', () => {
    const s = new Sheet();
    s.set('A1', '=1/0');
    s.set('B1', '=A1+1');
    s.set('A2', '=1+');
    s.set('B2', '=A2*2');
    expect(s.get('B1')).toBe('#DIV0');
    expect(s.get('B2')).toBe('#PARSE');
  });

  it('an error cell inside a range makes SUM show that error', () => {
    const s = new Sheet();
    s.set('A1', '=1/0');
    s.set('A2', '5');
    s.set('B1', '=SUM(A1:A2)');
    expect(s.get('B1')).toBe('#DIV0');
  });

  it('with several errors the first one met in left-to-right order is shown in a range', () => {
    const s = new Sheet();
    s.set('A1', '=1/0');
    s.set('A2', 'x');
    s.set('B1', '=SUM(A1:A2)');
    s.set('C1', 'x');
    s.set('C2', '=1/0');
    s.set('D1', '=SUM(C1:C2)');
    expect(s.get('B1')).toBe('#DIV0');
    expect(s.get('D1')).toBe('#VALUE');
  });

  it('a left operand error is shown before the right operand: A1+1/0 with text A1 gives #VALUE and 1/0+A1 gives #DIV0', () => {
    const s = new Sheet();
    s.set('A1', 'x');
    s.set('B1', '=A1+1/0');
    s.set('C1', '=1/0+A1');
    expect(s.get('B1')).toBe('#VALUE');
    expect(s.get('C1')).toBe('#DIV0');
  });

  it('SUM arguments are evaluated left to right: SUM(1/0, A1) with text A1 gives #DIV0', () => {
    const s = new Sheet();
    s.set('A1', 'x');
    s.set('B1', '=SUM(1/0, A1)');
    expect(s.get('B1')).toBe('#DIV0');
  });

  it('a cell that refers to itself directly gives #CYCLE', () => {
    const s = new Sheet();
    s.set('A1', '=A1+1');
    expect(s.get('A1')).toBe('#CYCLE');
  });

  it('two cells that refer to each other both give #CYCLE', () => {
    const s = new Sheet();
    s.set('A1', '=A2');
    s.set('A2', '=A1');
    expect(s.get('A1')).toBe('#CYCLE');
    expect(s.get('A2')).toBe('#CYCLE');
  });

  it('a cell that depends on a cycle through a range gives #CYCLE', () => {
    const s = new Sheet();
    s.set('A1', '=A2');
    s.set('A2', '=A1');
    s.set('B1', '=SUM(A1:A2)');
    expect(s.get('B1')).toBe('#CYCLE');
  });

  it('a cell depending on a cycle gives #CYCLE even when its own formula divides by zero', () => {
    const s = new Sheet();
    s.set('A1', '=A2');
    s.set('A2', '=A1');
    s.set('A3', '=A1/0');
    expect(s.get('A3')).toBe('#CYCLE');
  });

  it('a cycle shows #CYCLE instead of a text error in the same cell, and the cells depending on it give #CYCLE', () => {
    const s = new Sheet();
    s.set('A1', '=A2+A5');
    s.set('A2', '=A1');
    s.set('A5', 'x');
    expect(s.get('A1')).toBe('#CYCLE');
    expect(s.get('A2')).toBe('#CYCLE');
  });

  it('a cell outside any cycle keeps its own error when another part of the sheet has a cycle', () => {
    const s = new Sheet();
    s.set('A1', '=A2');
    s.set('A2', '=A1');
    s.set('C1', '=1/0');
    expect(s.get('C1')).toBe('#DIV0');
  });

  it('values reflect the current inputs: changing A1 changes the dependent B1 on the next get', () => {
    const s = new Sheet();
    s.set('A1', '2');
    s.set('B1', '=A1*10');
    expect(s.get('B1')).toBe(20);
    s.set('A1', '5');
    expect(s.get('B1')).toBe(50);
  });

  it('breaking a cycle by changing an input gives the computed values again', () => {
    const s = new Sheet();
    s.set('A1', '=A2');
    s.set('A2', '=A1');
    expect(s.get('A1')).toBe('#CYCLE');
    s.set('A2', '3');
    expect(s.get('A1')).toBe(3);
  });

  it('overwriting a referenced cell with text makes its dependants give #VALUE', () => {
    const s = new Sheet();
    s.set('A1', '2');
    s.set('B1', '=A1+1');
    expect(s.get('B1')).toBe(3);
    s.set('A1', 'hello');
    expect(s.get('B1')).toBe('#VALUE');
  });

  it('clearing a referenced cell with an empty raw value makes it count as 0 again', () => {
    const s = new Sheet();
    s.set('A1', '4');
    s.set('B1', '=A1+1');
    expect(s.get('B1')).toBe(5);
    s.set('A1', '');
    expect(s.get('B1')).toBe(1);
  });
});
