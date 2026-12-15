function assertYear(year: number): void {
  if (!Number.isInteger(year) || year < 1) {
    throw new RangeError(`invalid year: ${String(year)}`);
  }
}

function assertMonth(month: number): void {
  if (!Number.isInteger(month) || month < 1 || month > 12) {
    throw new RangeError(`invalid month: ${String(month)}`);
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
  if (!Number.isInteger(day) || day < 1 || day > daysInMonth(year, month)) {
    throw new RangeError(`invalid day: ${String(day)}`);
  }
  let total = 0;
  for (let m = 1; m < month; m++) {
    total += daysInMonth(year, m);
  }
  return total + day;
}
