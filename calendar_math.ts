function checkYear(year: number): void {
  if (typeof year !== "number" || !Number.isInteger(year) || year < 1) {
    throw new RangeError("year must be an integer >= 1");
  }
}

function checkMonth(month: number): void {
  if (typeof month !== "number" || !Number.isInteger(month) || month < 1 || month > 12) {
    throw new RangeError("month must be an integer in 1..12");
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
  checkYear(year);
  checkMonth(month);
  const maxDay = daysInMonth(year, month);
  if (typeof day !== "number" || !Number.isInteger(day) || day < 1 || day > maxDay) {
    throw new RangeError("day is out of range for the given month");
  }
  let total = day;
  for (let m = 1; m < month; m++) {
    total += daysInMonth(year, m);
  }
  return total;
}
