const MONTH_DAYS: readonly number[] = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31];

function checkYear(year: number): void {
  if (!Number.isInteger(year) || year < 1) {
    throw new RangeError(`year must be an integer >= 1, got ${String(year)}`);
  }
}

function checkMonth(month: number): void {
  if (!Number.isInteger(month) || month < 1 || month > 12) {
    throw new RangeError(`month must be an integer 1-12, got ${String(month)}`);
  }
}

export function isLeapYear(year: number): boolean {
  checkYear(year);
  if (year % 400 === 0) {
    return true;
  }
  if (year % 100 === 0) {
    return false;
  }
  return year % 4 === 0;
}

export function daysInMonth(year: number, month: number): number {
  checkYear(year);
  checkMonth(month);
  if (month === 2 && isLeapYear(year)) {
    return 29;
  }
  return MONTH_DAYS[month - 1];
}

export function dayOfYear(year: number, month: number, day: number): number {
  checkYear(year);
  checkMonth(month);
  if (!Number.isInteger(day)) {
    throw new RangeError(`day must be an integer, got ${String(day)}`);
  }
  const maxDay = daysInMonth(year, month);
  if (day < 1 || day > maxDay) {
    throw new RangeError(`day must be 1-${maxDay} for month ${month}, got ${String(day)}`);
  }
  let total = day;
  for (let m = 1; m < month; m++) {
    total += daysInMonth(year, m);
  }
  return total;
}
