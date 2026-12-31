import { type KresData, timeToMinutes } from "./storage.ts";
import { findChild, findParent } from "./children_parents.ts";

function round2(value: number): number {
  return Math.round(value * 100) / 100;
}

const MONTH_PATTERN = /^\d{4}-(0[1-9]|1[0-2])$/;

export class Billing {
  data: KresData;

  constructor(data: KresData) {
    this.data = data;
  }

  setMonthlyFee(childId: number, amount: number): void {
    const child = findChild(this.data, childId);
    if (!Number.isFinite(amount) || amount < 0) {
      throw new RangeError("Aylık ücret 0 veya daha büyük bir sayı olmalı.");
    }
    child.monthlyFee = round2(amount);
  }

  setLateFee(perMinute: number, closingTime: string): void {
    if (!Number.isFinite(perMinute) || perMinute < 0) {
      throw new RangeError("Dakika ücreti 0 veya daha büyük bir sayı olmalı.");
    }
    timeToMinutes(closingTime);
    this.data.latePerMinute = perMinute;
    this.data.closingTime = closingTime;
  }

  bill(month: string): void {
    if (!MONTH_PATTERN.test(month)) {
      throw new RangeError(`Ay YYYY-AA biçiminde olmalı: ${month}`);
    }
    for (const child of this.data.children) {
      if (child.monthlyFee === null) {
        continue;
      }
      if (child.billedMonths.includes(month)) {
        continue;
      }
      child.balance = round2(child.balance + child.monthlyFee);
      child.billedMonths.push(month);
    }
  }

  pay(parentId: number, amount: number): void {
    if (!Number.isFinite(amount) || amount <= 0) {
      throw new RangeError("Ödeme 0'dan büyük bir sayı olmalı.");
    }
    const parent = findParent(this.data, parentId);
    const child = findChild(this.data, parent.childId);
    child.balance = round2(child.balance - amount);
  }

  debt(parentId: number): number {
    const parent = findParent(this.data, parentId);
    const child = findChild(this.data, parent.childId);
    return child.balance;
  }

  recordLateFee(childId: number, pickupTime: string): number {
    const child = findChild(this.data, childId);
    const pickupMinutes = timeToMinutes(pickupTime);
    if (this.data.closingTime === null || this.data.latePerMinute <= 0) {
      return 0;
    }
    const closingMinutes = timeToMinutes(this.data.closingTime);
    const minutesLate = Math.max(0, pickupMinutes - closingMinutes);
    const fee = round2(minutesLate * this.data.latePerMinute);
    if (fee > 0) {
      child.balance = round2(child.balance + fee);
    }
    return fee;
  }
}
