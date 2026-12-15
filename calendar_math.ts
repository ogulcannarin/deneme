const MONTH_DAYS: readonly number[] = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31];

function assertMonth(month: number): void {
  if (!Number.isInteger(month) || month < 1 || month > 12) {
    throw new RangeError(`month must be an integer between 1 and 12, got ${month}`);
  }
}

export function isLeapYear(year: number): boolean {
  return year % 4 === 0 && (year % 100 !== 0 || year % 400 === 0);
}

export function daysInMonth(year: number, month: number): number {
  assertMonth(month);
  if (month === 2) {
    return isLeapYear(year) ? 29 : 28;
  }
  return MONTH_DAYS[month - 1];
}

export function dayOfYear(year: number, month: number, day: number): number {
  if (!Number.isInteger(year) || !Number.isInteger(month) || !Number.isInteger(day)) {
    throw new RangeError('year, month and day must be integers');
  }
  if (year < 1) {
    throw new RangeError(`year must be at least 1, got ${year}`);
  }
  assertMonth(month);
  const dim = daysInMonth(year, month);
  if (day < 1 || day > dim) {
    throw new RangeError(`day must be between 1 and ${dim} for month ${month}, got ${day}`);
  }
  let total = 0;
  for (let m = 1; m < month; m++) {
    total += daysInMonth(year, m);
  }
  return total + day;
}
