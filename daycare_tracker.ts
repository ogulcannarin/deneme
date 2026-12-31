import { existsSync, readFileSync, writeFileSync } from 'node:fs';
import {
  type ChildRecord,
  type KresData,
  checkDay,
  deserialize,
  emptyData,
  isDay,
  serialize,
  timeToMinutes,
} from './storage.ts';
import { Attendance } from './attendance.ts';

const DEFAULT_DATA_FILE = 'kres_kayitlari.json';
const USAGE = 'Kullanım: node daycare_tracker.ts [--data <dosya>] <komut> ...';

const SHOW_WORDS = ['show', 'goster', 'göster', 'listele'];
const MENU_WORDS = ['menu', 'menü', 'yemek'];
const DEBT_WORDS = ['debt', 'borc', 'borç', 'bakiye'];
const BILL_WORDS = ['bill', 'fatura', 'faturala'];
const PICKUP_WORDS = ['pickup', 'al', 'teslim', 'cikis', 'çıkış'];
const ARRIVE_WORDS = ['arrive', 'geldi', 'gelis', 'geliş', 'giris', 'giriş'];
const ALLERGY_WORDS = ['allergy', 'alerji', 'add-allergy'];
const ALLOW_WORDS = ['allow', 'izin', 'izinli', 'yetkili', 'add-pickup', 'add-allow'];
const PARENT_WORDS = ['parent', 'veli', 'add-parent'];
const FEE_WORDS = ['fee', 'ucret', 'ücret', 'set-fee'];
const PAY_WORDS = ['pay', 'ode', 'öde', 'odeme', 'ödeme'];
const LATE_WORDS = ['late', 'gec', 'geç', 'kapanis', 'kapanış', 'set-late-fee', 'set-late'];
const CHILD_WORDS = ['child', 'cocuk', 'çocuk', 'kayit', 'kayıt', 'add', 'add-child'];

interface Outcome {
  lines: string[];
  changed: boolean;
}

interface DataOption {
  path: string;
  rest: string[];
}

function takeDataOption(argv: string[]): DataOption {
  const index = argv.indexOf('--data');
  if (index === -1) {
    return { path: DEFAULT_DATA_FILE, rest: argv };
  }
  const value = argv[index + 1];
  if (value === undefined) {
    throw new Error('--data bir dosya adı ister.');
  }
  return {
    path: value,
    rest: [...argv.slice(0, index), ...argv.slice(index + 2)],
  };
}

function loadData(path: string): KresData {
  if (!existsSync(path)) {
    return emptyData();
  }
  try {
    return deserialize(readFileSync(path, 'utf8'));
  } catch {
    throw new Error(`Veri dosyası okunamadı: ${path}`);
  }
}

function parseId(text: string | undefined, label: string): number {
  if (text === undefined || !/^\d+$/.test(text)) {
    throw new RangeError(`${label} bir sayı olmalı.`);
  }
  return Number(text);
}

function parseAmount(text: string | undefined, label: string): number {
  if (text === undefined || !/^\d+(\.\d+)?$/.test(text)) {
    throw new RangeError(`${label} bir sayı olmalı.`);
  }
  return Number(text);
}

function nameOf(data: KresData, childId: number): string {
  const child = data.children.find((c) => c.id === childId);
  return child === undefined ? `#${childId}` : child.name;
}

function findChild(data: KresData, childId: number): ChildRecord {
  const child = data.children.find((c) => c.id === childId);
  if (child === undefined) {
    throw new RangeError(`Çocuk bulunamadı: ${childId}`);
  }
  return child;
}

function findParentChild(data: KresData, parentId: number): ChildRecord {
  const parent = data.parents.find((p) => p.id === parentId);
  if (parent === undefined) {
    throw new RangeError(`Veli bulunamadı: ${parentId}`);
  }
  return findChild(data, parent.childId);
}

function listText(items: string[]): string {
  return items.length > 0 ? items.join(', ') : '-';
}

// Today's date from the system clock, written YYYY-MM-DD.
function todayText(): string {
  const now = new Date();
  const year = String(now.getFullYear()).padStart(4, '0');
  const month = String(now.getMonth() + 1).padStart(2, '0');
  const day = String(now.getDate()).padStart(2, '0');
  return `${year}-${month}-${day}`;
}

// Child registry operations.
function addChild(data: KresData, name: string): number {
  const trimmed = name.trim();
  if (trimmed.length === 0) {
    throw new Error('Çocuk adı boş olamaz.');
  }
  const id = data.nextChildId;
  data.nextChildId += 1;
  data.children.push({
    id,
    name: trimmed,
    pickupPersons: [],
    allergies: [],
    monthlyFee: null,
    billedMonths: [],
    balance: 0,
  });
  return id;
}

function addParent(data: KresData, childId: number, name: string): number {
  findChild(data, childId);
  const trimmed = name.trim();
  if (trimmed.length === 0) {
    throw new Error('Veli adı boş olamaz.');
  }
  const id = data.nextParentId;
  data.nextParentId += 1;
  data.parents.push({ id, name: trimmed, childId });
  return id;
}

function addAllergy(data: KresData, childId: number, allergy: string): void {
  const child = findChild(data, childId);
  const trimmed = allergy.trim();
  if (trimmed.length === 0) {
    throw new Error('Alerji adı boş olamaz.');
  }
  if (!child.allergies.includes(trimmed)) {
    child.allergies.push(trimmed);
  }
}

function addPickupPerson(data: KresData, childId: number, name: string): void {
  const child = findChild(data, childId);
  const trimmed = name.trim();
  if (trimmed.length === 0) {
    throw new Error('İzinli kişi adı boş olamaz.');
  }
  if (!child.pickupPersons.includes(trimmed)) {
    child.pickupPersons.push(trimmed);
  }
}

// Billing operations.
function setMonthlyFee(data: KresData, childId: number, amount: number): void {
  findChild(data, childId).monthlyFee = amount;
}

function billMonth(data: KresData, month: string): void {
  if (!/^\d{4}-\d{2}$/.test(month)) {
    throw new RangeError('Ay YYYY-AA biçiminde olmalı.');
  }
  for (const child of data.children) {
    if (child.monthlyFee === null || child.billedMonths.includes(month)) {
      continue;
    }
    child.balance += child.monthlyFee;
    child.billedMonths.push(month);
  }
}

function debtOf(data: KresData, parentId: number): number {
  return findParentChild(data, parentId).balance;
}

function pay(data: KresData, parentId: number, amount: number): void {
  findParentChild(data, parentId).balance -= amount;
}

function setLateFee(data: KresData, perMinute: number, closingTime: string): void {
  timeToMinutes(closingTime);
  data.latePerMinute = perMinute;
  data.closingTime = closingTime;
}

// Late pickup fee, judged only by the pickup time.
function recordLateFee(data: KresData, childId: number, pickupTime: string): number {
  const child = findChild(data, childId);
  if (data.closingTime === null || data.latePerMinute <= 0) {
    return 0;
  }
  const late = timeToMinutes(pickupTime) - timeToMinutes(data.closingTime);
  if (late <= 0) {
    return 0;
  }
  const fee = late * data.latePerMinute;
  child.balance += fee;
  return fee;
}

// Allergy check of a menu against the children's allergies.
function menuAllergyCheck(data: KresData, menu: string[]): { childName: string; allergy: string; menuItem: string }[] {
  const matches: { childName: string; allergy: string; menuItem: string }[] = [];
  for (const child of data.children) {
    for (const allergy of child.allergies) {
      const key = allergy.toLocaleLowerCase('tr');
      for (const item of menu) {
        if (item.toLocaleLowerCase('tr').includes(key)) {
          matches.push({ childName: child.name, allergy, menuItem: item });
        }
      }
    }
  }
  return matches;
}

// day undefined lists every arrival and pickup; a day lists only that day's.
function showLines(data: KresData, day: string | undefined): string[] {
  const lines: string[] = [];
  if (data.children.length === 0) {
    lines.push('Kayıtlı çocuk yok.');
  }
  for (const c of data.children) {
    const parents = data.parents.filter((p) => p.childId === c.id).map((p) => p.name);
    lines.push(
      `${c.id}. ${c.name} | veliler: ${listText(parents)} | izinli: ${listText(c.pickupPersons)} | alerjiler: ${listText(c.allergies)}`,
    );
  }
  for (const a of data.arrivals) {
    if (day !== undefined && a.day !== day) {
      continue;
    }
    lines.push(`Geliş: ${nameOf(data, a.childId)} ${a.day ?? 'tarihsiz'} ${a.time}`);
  }
  for (const p of data.pickups) {
    if (day !== undefined && p.day !== day) {
      continue;
    }
    lines.push(`Alış: ${nameOf(data, p.childId)}, ${p.collector} tarafından ${p.day ?? 'tarihsiz'} ${p.time}`);
  }
  return lines;
}

function run(args: string[], data: KresData): Outcome {
  if (args.length === 0) {
    throw new Error(USAGE);
  }
  const cmd = args[0].toLocaleLowerCase('tr');
  const rest = args.slice(1);
  const attendance = new Attendance(data);

  if (SHOW_WORDS.includes(cmd)) {
    if (rest.length > 0) {
      const day = checkDay(rest[0]);
      return { lines: showLines(data, day), changed: false };
    }
    return { lines: showLines(data, undefined), changed: false };
  }

  if (MENU_WORDS.includes(cmd)) {
    const items = rest
      .join(',')
      .split(',')
      .map((s) => s.trim())
      .filter((s) => s.length > 0);
    if (items.length === 0) {
      throw new Error('Menü boş olamaz.');
    }
    const matches = menuAllergyCheck(data, items);
    if (matches.length === 0) {
      return { lines: ['Alerji uyarısı yok.'], changed: false };
    }
    return {
      lines: matches.map((m) => `${m.childName} (${m.allergy}) dikkat: ${m.menuItem}`),
      changed: false,
    };
  }

  if (DEBT_WORDS.includes(cmd)) {
    const parentId = parseId(rest[0], 'Veli numarası');
    return { lines: [`${parentId} numaralı velinin borcu: ${debtOf(data, parentId)}`], changed: false };
  }

  if (BILL_WORDS.includes(cmd)) {
    const month = rest[0] ?? '';
    billMonth(data, month);
    return { lines: [`${month} faturalandı.`], changed: true };
  }

  if (PICKUP_WORDS.includes(cmd)) {
    if (rest.length < 3) {
      throw new Error('Kullanım: al <çocukNo> <kişi> [gün] <saat>');
    }
    const childId = parseId(rest[0], 'Çocuk numarası');
    const time = rest[rest.length - 1];
    let day = todayText();
    let end = rest.length - 1;
    if (rest.length >= 4 && isDay(rest[rest.length - 2])) {
      day = rest[rest.length - 2];
      end = rest.length - 2;
    }
    const collector = rest.slice(1, end).join(' ').trim();
    if (collector.length === 0) {
      throw new Error('İzinli kişi adı boş olamaz.');
    }
    attendance.pickUp(childId, collector, day, time);
    const name = findChild(data, childId).name;
    const fee = recordLateFee(data, childId, time);
    const lines = [`${name}, ${collector} tarafından ${day} ${time} alındı.`];
    if (fee > 0) {
      lines.push(`Geç alma ücreti: ${fee}`);
    }
    return { lines, changed: true };
  }

  if (ARRIVE_WORDS.includes(cmd)) {
    if (rest.length !== 2 && rest.length !== 3) {
      throw new Error('Kullanım: geliş <çocukNo> [gün] <saat>');
    }
    const childId = parseId(rest[0], 'Çocuk numarası');
    const time = rest[rest.length - 1];
    const day = rest.length === 3 ? checkDay(rest[1]) : todayText();
    attendance.arrive(childId, day, time);
    return { lines: [`${findChild(data, childId).name} geldi: ${day} ${time}`], changed: true };
  }

  if (ALLERGY_WORDS.includes(cmd)) {
    const childId = parseId(rest[0], 'Çocuk numarası');
    addAllergy(data, childId, rest.slice(1).join(' '));
    return { lines: ['Alerji kaydedildi.'], changed: true };
  }

  if (ALLOW_WORDS.includes(cmd)) {
    const childId = parseId(rest[0], 'Çocuk numarası');
    addPickupPerson(data, childId, rest.slice(1).join(' '));
    return { lines: ['İzinli kişi kaydedildi.'], changed: true };
  }

  if (PARENT_WORDS.includes(cmd)) {
    const childId = parseId(rest[0], 'Çocuk numarası');
    const parentId = addParent(data, childId, rest.slice(1).join(' '));
    return { lines: [`Veli eklendi: ${parentId}`], changed: true };
  }

  if (FEE_WORDS.includes(cmd)) {
    const childId = parseId(rest[0], 'Çocuk numarası');
    setMonthlyFee(data, childId, parseAmount(rest[1], 'Aylık ücret'));
    return { lines: ['Aylık ücret kaydedildi.'], changed: true };
  }

  if (PAY_WORDS.includes(cmd)) {
    const parentId = parseId(rest[0], 'Veli numarası');
    pay(data, parentId, parseAmount(rest[1], 'Ödeme'));
    return { lines: [`${parentId} numaralı velinin borcu: ${debtOf(data, parentId)}`], changed: true };
  }

  if (LATE_WORDS.includes(cmd)) {
    const perMinute = parseAmount(rest[0], 'Dakika ücreti');
    setLateFee(data, perMinute, rest[1] ?? '');
    return { lines: ['Geç alma ücreti kaydedildi.'], changed: true };
  }

  if (CHILD_WORDS.includes(cmd)) {
    const id = addChild(data, rest.join(' '));
    return { lines: [`Çocuk eklendi: ${id}`], changed: true };
  }

  throw new Error(`Bilinmeyen komut: ${args[0]}\n${USAGE}`);
}

function main(): void {
  try {
    const option = takeDataOption(process.argv.slice(2));
    const data = loadData(option.path);
    const outcome = run(option.rest, data);
    if (outcome.changed) {
      writeFileSync(option.path, serialize(data), 'utf8');
    }
    for (const line of outcome.lines) {
      console.log(line);
    }
  } catch (err) {
    const message = err instanceof Error ? err.message : String(err);
    console.error(message);
    process.exitCode = 2;
  }
}

main();
