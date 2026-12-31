import { type KresData, timeToMinutes } from "./storage.ts";
import { findChild } from "./children_parents.ts";

export class Attendance {
  data: KresData;

  constructor(data: KresData) {
    this.data = data;
  }

  arrive(childId: number, time: string): void {
    findChild(this.data, childId);
    timeToMinutes(time);
    this.data.arrivals.push({ childId, time });
  }

  pickUp(childId: number, collector: string, time: string): void {
    const child = findChild(this.data, childId);
    timeToMinutes(time);
    const name = collector.trim();
    if (!child.pickupPersons.includes(name)) {
      throw new Error(`${name} bu çocuğu almaya izinli değil.`);
    }
    this.data.pickups.push({ childId, collector: name, time });
  }
}
