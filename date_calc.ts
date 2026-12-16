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
