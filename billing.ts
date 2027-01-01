import { type KresData, timeToMinutes, roundMoney, type ChildRecord, type ParentRecord } from "./storage.ts";

const MONTH_PATTERN = /^\d{4}-(0[1-9]|1[0-2])$/;

function findChild(data: KresData, childId: number): ChildRecord {
  const child = data.children.find((c) => c.id === childId);
  if (child === undefined) {
    throw new RangeError(`Çocuk bulunamadı: ${childId}`);
  }
  return child;
}

function findParent(data: KresData, parentId: number): ParentRecord {
  const parent = data.parents.find((p) => p.id === parentId);
  if (parent === undefined) {
    throw new RangeError(`Veli bulunamadı: ${parentId}`);
  }
  return parent;
}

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
    child.monthlyFee = roundMoney(amount);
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
      child.balance = roundMoney(child.balance + child.monthlyFee);
      child.billedMonths.push(month);
    }
  }

  pay(parentId: number, amount: number): void {
    if (!Number.isFinite(amount) || amount <= 0) {
      throw new RangeError("Ödeme 0'dan büyük bir sayı olmalı.");
    }
    const parent = findParent(this.data, parentId);
    const child = findChild(this.data, parent.childId);
    child.balance = roundMoney(child.balance - amount);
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
    const fee = roundMoney(minutesLate * this.data.latePerMinute);
    if (fee > 0) {
      child.balance = roundMoney(child.balance + fee);
    }
    return fee;
  }
}
