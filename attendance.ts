import { type KresData, timeToMinutes, checkDate, type ChildRecord } from "./storage.ts";

function findChild(data: KresData, childId: number): ChildRecord {
  const child = data.children.find((c) => c.id === childId);
  if (child === undefined) {
    throw new RangeError(`Çocuk bulunamadı: ${childId}`);
  }
  return child;
}

export class Attendance {
  data: KresData;

  constructor(data: KresData) {
    this.data = data;
  }

  arrive(childId: number, time: string, date?: string): void {
    findChild(this.data, childId);
    timeToMinutes(time);
    const day = checkDate(date ?? todayText());
    this.data.arrivals.push({ childId, time, date: day });
  }

  pickUp(childId: number, collector: string, time: string, date?: string): void {
    const child = findChild(this.data, childId);
    timeToMinutes(time);
    const day = checkDate(date ?? todayText());
    const name = collector.trim();
    if (!child.pickupPersons.includes(name)) {
      throw new Error(`${name} bu çocuğu almaya izinli değil.`);
    }
    this.data.pickups.push({ childId, collector: name, time, date: day });
  }
}

function todayText(): string {
  const now = new Date();
  const year = String(now.getFullYear()).padStart(4, "0");
  const month = String(now.getMonth() + 1).padStart(2, "0");
  const day = String(now.getDate()).padStart(2, "0");
  return `${year}-${month}-${day}`;
}
