function assertInteger(name: string, value: number): void {
  if (!Number.isInteger(value)) {
    throw new RangeError(`${name} must be an integer`);
  }
}

function assertYear(year: number): void {
  assertInteger("year", year);
  if (year < 1) {
    throw new RangeError("year must be at least 1");
  }
}

function assertMonth(month: number): void {
  assertInteger("month", month);
  if (month < 1 || month > 12) {
    throw new RangeError("month must be between 1 and 12");
  }
}

export function isLeapYear(year: number): boolean {
  assertYear(year);
  return (year % 4 === 0 && year % 100 !== 0) || year % 400 === 0;
}

export function daysInMonth(year: number, month: number): number {
  assertYear(year);
  assertMonth(month);
  switch (month) {
    case 2:
      return isLeapYear(year) ? 29 : 28;
    case 4:
    case 6:
    case 9:
    case 11:
      return 30;
    default:
      return 31;
  }
}

export function dayOfYear(year: number, month: number, day: number): number {
  assertYear(year);
  assertMonth(month);
  assertInteger("day", day);
  const maxDay = daysInMonth(year, month);
  if (day < 1 || day > maxDay) {
    throw new RangeError("day is out of range for the given month");
  }
  let total = day;
  for (let m = 1; m < month; m++) {
    total += daysInMonth(year, m);
  }
  return total;
}
