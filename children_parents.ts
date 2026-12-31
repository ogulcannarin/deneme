import { type ChildRecord, type KresData, type ParentRecord } from "./storage.ts";

export interface ChildListing {
  id: number;
  name: string;
  parents: string[];
  pickupPersons: string[];
  allergies: string[];
}

export function findChild(data: KresData, childId: number): ChildRecord {
  const child = data.children.find((c) => c.id === childId);
  if (child === undefined) {
    throw new RangeError(`Çocuk bulunamadı: ${childId}`);
  }
  return child;
}

export function findParent(data: KresData, parentId: number): ParentRecord {
  const parent = data.parents.find((p) => p.id === parentId);
  if (parent === undefined) {
    throw new RangeError(`Veli bulunamadı: ${parentId}`);
  }
  return parent;
}

function cleanText(text: string, label: string): string {
  const clean = text.trim();
  if (clean.length === 0) {
    throw new RangeError(`${label} boş olamaz.`);
  }
  return clean;
}

export class Registry {
  data: KresData;

  constructor(data: KresData) {
    this.data = data;
  }

  addChild(name: string): number {
    const clean = cleanText(name, "Çocuk adı");
    const id = this.data.nextChildId;
    this.data.nextChildId = id + 1;
    this.data.children.push({
      id,
      name: clean,
      pickupPersons: [],
      allergies: [],
      monthlyFee: null,
      billedMonths: [],
      balance: 0,
    });
    return id;
  }

  addParent(childId: number, name: string): number {
    const clean = cleanText(name, "Veli adı");
    findChild(this.data, childId);
    const id = this.data.nextParentId;
    this.data.nextParentId = id + 1;
    this.data.parents.push({ id, name: clean, childId });
    return id;
  }

  addPickupPerson(childId: number, name: string): void {
    const clean = cleanText(name, "İzinli kişi adı");
    const child = findChild(this.data, childId);
    child.pickupPersons.push(clean);
  }

  addAllergy(childId: number, allergy: string): void {
    const clean = cleanText(allergy, "Alerji");
    const child = findChild(this.data, childId);
    child.allergies.push(clean);
  }

  listAll(): ChildListing[] {
    return this.data.children.map((child) => ({
      id: child.id,
      name: child.name,
      parents: this.data.parents
        .filter((p) => p.childId === child.id)
        .map((p) => p.name),
      pickupPersons: [...child.pickupPersons],
      allergies: [...child.allergies],
    }));
  }
}
