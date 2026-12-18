import { describe, it, expect } from 'vitest';
import { mergeAccounts, nameConflicts, type Account } from './account_merge';

describe('mergeAccounts', () => {
  it('merges the example accounts: Ayşe gets a@x.com and ak@z.com, Bob keeps b@y.com', () => {
    const input: Account[] = [
      { name: 'Ayşe', emails: ['a@x.com'] },
      { name: 'Bob', emails: ['b@y.com'] },
      { name: 'Ayse K', emails: [' A@X.com ', 'ak@z.com'] },
    ];
    expect(mergeAccounts(input)).toEqual([
      { name: 'Ayşe', emails: ['a@x.com', 'ak@z.com'] },
      { name: 'Bob', emails: ['b@y.com'] },
    ]);
  });

  it('accounts sharing an e-mail after trimming and lower-casing are one person', () => {
    const input: Account[] = [
      { name: 'A', emails: ['  Foo@Bar.COM '] },
      { name: 'B', emails: ['foo@bar.com'] },
    ];
    expect(mergeAccounts(input)).toEqual([{ name: 'A', emails: ['foo@bar.com'] }]);
  });

  it('accounts linked through a chain of shared e-mails form one person even if the first and last share nothing', () => {
    const input: Account[] = [
      { name: 'A', emails: ['a@x'] },
      { name: 'B', emails: ['a@x', 'b@x'] },
      { name: 'C', emails: ['b@x'] },
    ];
    expect(mergeAccounts(input)).toEqual([{ name: 'A', emails: ['a@x', 'b@x'] }]);
  });

  it('the name of a merged person is the name of its earliest account in the input', () => {
    const input: Account[] = [
      { name: 'Old', emails: ['p@x'] },
      { name: 'New', emails: ['p@x', 'q@x'] },
    ];
    expect(mergeAccounts(input)).toEqual([{ name: 'Old', emails: ['p@x', 'q@x'] }]);
  });

  it('emails of a merged person are the union of its accounts emails without duplicates', () => {
    const input: Account[] = [
      { name: 'P', emails: ['a@x', 'b@x'] },
      { name: 'P', emails: ['B@x ', 'c@x', 'a@x'] },
    ];
    expect(mergeAccounts(input)).toEqual([{ name: 'P', emails: ['a@x', 'b@x', 'c@x'] }]);
  });

  it('an e-mail repeated within one account appears once in the output', () => {
    expect(mergeAccounts([{ name: 'P', emails: ['d@x', 'D@X'] }])).toEqual([{ name: 'P', emails: ['d@x'] }]);
  });

  it('emails are sorted in plain string order so a10@x comes before a2@x', () => {
    const input: Account[] = [{ name: 'P', emails: ['b@x', 'a2@x', 'A10@x'] }];
    expect(mergeAccounts(input)).toEqual([{ name: 'P', emails: ['a10@x', 'a2@x', 'b@x'] }]);
  });

  it('an account with an empty e-mail list is output alone with emails equal to an empty array', () => {
    const input: Account[] = [
      { name: 'NoMail', emails: [] },
      { name: 'Other', emails: ['o@x'] },
    ];
    expect(mergeAccounts(input)).toEqual([
      { name: 'NoMail', emails: [] },
      { name: 'Other', emails: ['o@x'] },
    ]);
  });

  it('accounts whose e-mails are all blank are never merged and each is output alone with emails equal to an empty array', () => {
    const input: Account[] = [
      { name: 'Blank1', emails: ['  ', ''] },
      { name: 'Blank2', emails: [' '] },
    ];
    expect(mergeAccounts(input)).toEqual([
      { name: 'Blank1', emails: [] },
      { name: 'Blank2', emails: [] },
    ]);
  });

  it('blank e-mails are ignored when the account also has real e-mails', () => {
    expect(mergeAccounts([{ name: 'P', emails: ['  ', 'a@x'] }])).toEqual([{ name: 'P', emails: ['a@x'] }]);
  });

  it('two accounts with empty e-mail lists and the same name are not merged', () => {
    const input: Account[] = [
      { name: 'Same', emails: [] },
      { name: 'Same', emails: [] },
    ];
    expect(mergeAccounts(input)).toEqual([
      { name: 'Same', emails: [] },
      { name: 'Same', emails: [] },
    ]);
  });

  it('output order follows the input position of each person first account', () => {
    const input: Account[] = [
      { name: 'Blank', emails: [] },
      { name: 'X', emails: ['x@x'] },
      { name: 'Y', emails: ['x@x'] },
      { name: 'Lone', emails: ['l@x'] },
    ];
    expect(mergeAccounts(input)).toEqual([
      { name: 'Blank', emails: [] },
      { name: 'X', emails: ['x@x'] },
      { name: 'Lone', emails: ['l@x'] },
    ]);
  });

  it('mergeAccounts does not modify the input array or its account objects', () => {
    const input: Account[] = [
      { name: 'A', emails: [' A@x ', 'b@x'] },
      { name: 'B', emails: ['b@X'] },
    ];
    const snapshot = JSON.parse(JSON.stringify(input)) as Account[];
    const result = mergeAccounts(input);
    expect(result).toEqual([{ name: 'A', emails: ['a@x', 'b@x'] }]);
    expect(input).toEqual(snapshot);
    expect(input.length).toBe(2);
  });

  it('mergeAccounts returns an empty array for empty input', () => {
    expect(mergeAccounts([])).toEqual([]);
  });

  it('a chain of 100000 accounts merges into one person with 100001 e-mails', () => {
    const input: Account[] = [];
    for (let i = 0; i < 100000; i++) {
      input.push({ name: `n${i}`, emails: [`u${i}@x.com`, `u${i + 1}@x.com`] });
    }
    const result = mergeAccounts(input);
    expect(result.length).toBe(1);
    expect(result[0].name).toBe('n0');
    expect(result[0].emails.length).toBe(100001);
  });

  it('100000 accounts with distinct e-mails give 100000 people in input order', () => {
    const input: Account[] = [];
    for (let i = 0; i < 100000; i++) {
      input.push({ name: `n${i}`, emails: [`e${i}@x.com`] });
    }
    const result = mergeAccounts(input);
    expect(result.length).toBe(100000);
    expect(result[0].name).toBe('n0');
    expect(result[99999].name).toBe('n99999');
  });

  it('e-mails are lower-cased with String toLowerCase so non-ASCII letters also match', () => {
    const input: Account[] = [
      { name: 'A', emails: ['Ç@X.com'] },
      { name: 'B', emails: ['ç@x.com'] },
    ];
    expect(mergeAccounts(input)).toEqual([{ name: 'A', emails: ['ç@x.com'] }]);
  });
});

describe('nameConflicts', () => {
  it('the example gives [[Ayse K, Ayşe]]', () => {
    const input: Account[] = [
      { name: 'Ayşe', emails: ['a@x.com'] },
      { name: 'Bob', emails: ['b@y.com'] },
      { name: 'Ayse K', emails: [' A@X.com ', 'ak@z.com'] },
    ];
    expect(nameConflicts(input)).toEqual([['Ayse K', 'Ayşe']]);
  });

  it('distinct names of one person are sorted in plain code-unit order', () => {
    const input: Account[] = [
      { name: 'b', emails: ['x@x'] },
      { name: 'B', emails: ['x@x'] },
      { name: 'a', emails: ['x@x'] },
    ];
    expect(nameConflicts(input)).toEqual([['B', 'a', 'b']]);
  });

  it('names are compared exactly so Bob and bob conflict', () => {
    const input: Account[] = [
      { name: 'Bob', emails: ['x@x'] },
      { name: 'bob', emails: ['x@x'] },
    ];
    expect(nameConflicts(input)).toEqual([['Bob', 'bob']]);
  });

  it('names are compared exactly so Bob and Bob with a trailing space conflict', () => {
    const input: Account[] = [
      { name: 'Bob', emails: ['x@x'] },
      { name: 'Bob ', emails: ['x@x'] },
    ];
    expect(nameConflicts(input)).toEqual([['Bob', 'Bob ']]);
  });

  it('a person whose accounts all use one name is not listed', () => {
    const input: Account[] = [
      { name: 'Same', emails: ['x@x'] },
      { name: 'Same', emails: ['X@x '] },
    ];
    expect(nameConflicts(input)).toEqual([]);
  });

  it('accounts with empty e-mail lists and different names are not listed as conflicts', () => {
    const input: Account[] = [
      { name: 'a', emails: [] },
      { name: 'b', emails: [] },
    ];
    expect(nameConflicts(input)).toEqual([]);
  });

  it('groups are listed in the same order as the merged output', () => {
    const input: Account[] = [
      { name: 'Y1', emails: ['y@x'] },
      { name: 'X1', emails: ['x@x'] },
      { name: 'Y2', emails: ['y@x'] },
      { name: 'X2', emails: ['x@x'] },
    ];
    expect(nameConflicts(input)).toEqual([['Y1', 'Y2'], ['X1', 'X2']]);
  });

  it('a conflicting person formed through a chain is listed with all distinct names sorted', () => {
    const input: Account[] = [
      { name: 'C', emails: ['b@x'] },
      { name: 'A', emails: ['a@x'] },
      { name: 'B', emails: ['a@x', 'b@x'] },
    ];
    expect(nameConflicts(input)).toEqual([['A', 'B', 'C']]);
  });

  it('a name repeated among accounts appears once in the conflict group', () => {
    const input: Account[] = [
      { name: 'A', emails: ['a@x'] },
      { name: 'A', emails: ['a@x'] },
      { name: 'B', emails: ['a@x'] },
    ];
    expect(nameConflicts(input)).toEqual([['A', 'B']]);
  });

  it('nameConflicts returns an empty array for empty input', () => {
    expect(nameConflicts([])).toEqual([]);
  });
});
