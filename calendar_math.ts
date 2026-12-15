// Calendar arithmetic helpers (Gregorian calendar, no external dependencies).

const MONTH_LENGTHS: readonly number[] = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31];

function assertYear(year: number): void {
  if (!Number.isInteger(year) || year < 1) {
    throw new RangeError(`year must be an integer >= 1, got ${String(year)}`);
  }
}

function assertMonth(month: number): void {
  if (!Number.isInteger(month) || month < 1 || month > 12) {
    throw new RangeError(`month must be an integer in 1..12, got ${String(month)}`);
  }
}

export function isLeapYear(year: number): boolean {
  assertYear(year);
  return (year % 4 === 0 && year % 100 !== 0) || year % 400 === 0;
}

export function daysInMonth(year: number, month: number): number {
  assertYear(year);
  assertMonth(month);
  if (month === 2) {
    return isLeapYear(year) ? 29 : 28;
  }
  return MONTH_LENGTHS[month - 1];
}

export function dayOfYear(year: number, month: number, day: number): number {
  assertYear(year);
  assertMonth(month);
  const maxDay = daysInMonth(year, month);
  if (!Number.isInteger(day) || day < 1 || day > maxDay) {
    throw new RangeError(`day must be an integer in 1..${maxDay} for month ${month}, got ${String(day)}`);
  }
  let total = 0;
  for (let m = 1; m < month; m++) {
    total += daysInMonth(year, m);
  }
  return total + day;
}
