export interface ChildRecord {
  id: number;
  name: string;
  pickupPersons: string[];
  allergies: string[];
  monthlyFee: number | null;
  billedMonths: string[];
  balance: number;
}

export interface ParentRecord {
  id: number;
  name: string;
  childId: number;
}

export interface ArrivalRecord {
  childId: number;
  time: string;
  date?: string;
}

export interface PickupRecord {
  childId: number;
  collector: string;
  time: string;
  date?: string;
}

export interface KresData {
  nextChildId: number;
  nextParentId: number;
  children: ChildRecord[];
  parents: ParentRecord[];
  arrivals: ArrivalRecord[];
  pickups: PickupRecord[];
  closingTime: string | null;
  latePerMinute: number;
}

export function emptyData(): KresData {
  return {
    nextChildId: 1,
    nextParentId: 1,
    children: [],
    parents: [],
    arrivals: [],
    pickups: [],
    closingTime: null,
    latePerMinute: 0,
  };
}

export function serialize(data: KresData): string {
  return JSON.stringify(data, null, 2);
}

export function deserialize(text: string): KresData {
  const raw: unknown = JSON.parse(text);
  if (typeof raw !== "object" || raw === null || Array.isArray(raw)) {
    throw new TypeError("Veri dosyası geçersiz.");
  }
  const src = raw as Partial<KresData>;
  const base = emptyData();
  return {
    nextChildId: typeof src.nextChildId === "number" ? src.nextChildId : base.nextChildId,
    nextParentId: typeof src.nextParentId === "number" ? src.nextParentId : base.nextParentId,
    children: Array.isArray(src.children) ? src.children : [],
    parents: Array.isArray(src.parents) ? src.parents : [],
    arrivals: Array.isArray(src.arrivals) ? src.arrivals : [],
    pickups: Array.isArray(src.pickups) ? src.pickups : [],
    closingTime: typeof src.closingTime === "string" ? src.closingTime : null,
    latePerMinute: typeof src.latePerMinute === "number" ? src.latePerMinute : 0,
  };
}

const TIME_PATTERN = /^([01]\d|2[0-3]):[0-5]\d$/;
const DATE_PATTERN = /^(\d{4})-(\d{2})-(\d{2})$/;

export function isTime(text: string): boolean {
  return TIME_PATTERN.test(text);
}

// Converts HH:MM to minutes since midnight; throws RangeError for other text.
export function timeToMinutes(time: string): number {
  if (!TIME_PATTERN.test(time)) {
    throw new RangeError(`Saat HH:MM biçiminde olmalı: ${time}`);
  }
  const hours = Number(time.slice(0, 2));
  const minutes = Number(time.slice(3, 5));
  return hours * 60 + minutes;
}

// True for YYYY-AA-GG text that is a real calendar date.
export function isDate(text: string): boolean {
  const m = DATE_PATTERN.exec(text);
  if (m === null) {
    return false;
  }
  const year = Number(m[1]);
  const month = Number(m[2]);
  const day = Number(m[3]);
  if (month < 1 || month > 12 || day < 1) {
    return false;
  }
  const probe = new Date(Date.UTC(year, month - 1, day));
  return (
    probe.getUTCFullYear() === year &&
    probe.getUTCMonth() === month - 1 &&
    probe.getUTCDate() === day
  );
}

// Returns the date text unchanged, or throws RangeError when it is not a real date.
export function checkDate(text: string): string {
  if (!isDate(text)) {
    throw new RangeError(`Tarih YYYY-AA-GG biçiminde ve geçerli olmalı: ${text}`);
  }
  return text;
}

// Today's date on the local calendar of the running computer, as YYYY-AA-GG.
export function todayDate(): string {
  const now = new Date();
  const year = String(now.getFullYear()).padStart(4, "0");
  const month = String(now.getMonth() + 1).padStart(2, "0");
  const day = String(now.getDate()).padStart(2, "0");
  return `${year}-${month}-${day}`;
}

// Rounds an amount to cents; the value is cleaned to 15 significant digits first
// so that binary floating point noise does not flip a half cent.
export function roundMoney(value: number): number {
  const cents = Math.round(Number((value * 100).toPrecision(15)));
  return cents / 100;
}
