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
  day?: string;
  time: string;
}

export interface PickupRecord {
  childId: number;
  collector: string;
  day?: string;
  time: string;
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
  if (typeof raw !== 'object' || raw === null || Array.isArray(raw)) {
    throw new TypeError('Veri dosyası geçersiz.');
  }
  const src = raw as Partial<KresData>;
  const base = emptyData();
  return {
    nextChildId: typeof src.nextChildId === 'number' ? src.nextChildId : base.nextChildId,
    nextParentId: typeof src.nextParentId === 'number' ? src.nextParentId : base.nextParentId,
    children: Array.isArray(src.children) ? src.children : [],
    parents: Array.isArray(src.parents) ? src.parents : [],
    arrivals: Array.isArray(src.arrivals) ? src.arrivals : [],
    pickups: Array.isArray(src.pickups) ? src.pickups : [],
    closingTime: typeof src.closingTime === 'string' ? src.closingTime : null,
    latePerMinute: typeof src.latePerMinute === 'number' ? src.latePerMinute : 0,
  };
}

const TIME_PATTERN = /^([01]\d|2[0-3]):[0-5]\d$/;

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

const DAY_PATTERN = /^(\d{4})-(\d{2})-(\d{2})$/;

// True for a real calendar day written YYYY-MM-DD.
export function isDay(text: string): boolean {
  const match = DAY_PATTERN.exec(text);
  if (match === null) {
    return false;
  }
  const month = Number(match[2]);
  const day = Number(match[3]);
  if (month < 1 || month > 12 || day < 1) {
    return false;
  }
  const lastDay = new Date(Date.UTC(Number(match[1]), month, 0)).getUTCDate();
  return day <= lastDay;
}

// Returns the day unchanged, or throws RangeError when it is not YYYY-MM-DD.
export function checkDay(text: string): string {
  if (!isDay(text)) {
    throw new RangeError(`Tarih YYYY-AA-GG biçiminde olmalı: ${text}`);
  }
  return text;
}
