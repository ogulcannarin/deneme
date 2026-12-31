import { type ChildRecord, type KresData, checkDay, timeToMinutes } from './storage.ts';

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

  arrive(childId: number, day: string, time: string): void {
    findChild(this.data, childId);
    checkDay(day);
    timeToMinutes(time);
    this.data.arrivals.push({ childId, day, time });
  }

  pickUp(childId: number, collector: string, day: string, time: string): void {
    const child = findChild(this.data, childId);
    checkDay(day);
    timeToMinutes(time);
    const name = collector.trim();
    if (!child.pickupPersons.includes(name)) {
      throw new Error(`${name} bu çocuğu almaya izinli değil.`);
    }
    this.data.pickups.push({ childId, collector: name, day, time });
  }
}
