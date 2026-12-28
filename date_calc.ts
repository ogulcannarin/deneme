const CUMULATIVE_BEFORE_MONTH: readonly number[] = [0, 31, 59, 90, 120, 151, 181, 212, 243, 273, 304, 334];

function isInteger(value: number): boolean {
  return typeof value === "number" && Number.isInteger(value);
}

function assertYear(year: number): void {
  if (!isInteger(year) || year < 1) {
    throw new RangeError("year must be an integer >= 1");
  }
}

function assertMonth(month: number): void {
  if (!isInteger(month) || month < 1 || month > 12) {
    throw new RangeError("month must be an integer in 1..12");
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
  return month === 4 || month === 6 || month === 9 || month === 11 ? 30 : 31;
}

export function dayOfYear(year: number, month: number, day: number): number {
  assertYear(year);
  assertMonth(month);
  if (!isInteger(day)) {
    throw new RangeError("day must be an integer");
  }
  const maxDay = daysInMonth(year, month);
  if (day < 1 || day > maxDay) {
    throw new RangeError("day is out of range for the given month");
  }
  const leapBonus = month > 2 && isLeapYear(year) ? 1 : 0;
  return CUMULATIVE_BEFORE_MONTH[month - 1] + leapBonus + day;
}

// Number of days in all years before `year` (counted from 0001-01-01).
function daysBeforeYear(year: number): number {
  const y = year - 1;
  return y * 365 + Math.floor(y / 4) - Math.floor(y / 100) + Math.floor(y / 400);
}

// Ordinal day number where 0001-01-01 is 1.
function toOrdinal(year: number, month: number, day: number): number {
  return daysBeforeYear(year) + dayOfYear(year, month, day);
}

function fromOrdinal(ordinal: number): { year: number; month: number; day: number } {
  let rem = ordinal - 1;
  const cycles = Math.floor(rem / 146097);
  rem -= cycles * 146097;
  let year = 1 + cycles * 400;
  for (;;) {
    const len = isLeapYear(year) ? 366 : 365;
    if (rem < len) {
      break;
    }
    rem -= len;
    year += 1;
  }
  let month = 1;
  while (rem >= daysInMonth(year, month)) {
    rem -= daysInMonth(year, month);
    month += 1;
  }
  return { year, month, day: rem + 1 };
}

export function addDays(
  year: number,
  month: number,
  day: number,
  n: number
): { year: number; month: number; day: number } {
  const base = toOrdinal(year, month, day);
  if (!isInteger(n)) {
    throw new RangeError("n must be an integer");
  }
  const target = base + n;
  if (target < 1) {
    throw new RangeError("result is before year 1");
  }
  return fromOrdinal(target);
}

// Signed number of days from the first date to the second (second minus first).
// Both dates go through toOrdinal, so invalid dates throw RangeError as elsewhere.
export function daysBetween(
  year1: number,
  month1: number,
  day1: number,
  year2: number,
  month2: number,
  day2: number
): number {
  const first = toOrdinal(year1, month1, day1);
  const second = toOrdinal(year2, month2, day2);
  return second - first;
}
