import { existsSync, readFileSync, writeFileSync } from "node:fs";
import { checkDate, deserialize, emptyData, serialize, todayDate, type KresData, type ChildRecord } from "./storage.ts";
import { Attendance } from "./attendance.ts";
import { Billing } from "./billing.ts";

const DEFAULT_DATA_FILE = "kres_kayitlari.json";
const USAGE = "Kullanım: node daycare_tracker.ts [--data <dosya>] <komut> ...";
const DATE_LIKE = /^\d{4}-\d{2}-\d{2}$/;

const SHOW_WORDS = ["show", "goster", "göster", "listele"];
const MENU_WORDS = ["menu", "menü", "yemek"];
const DEBT_WORDS = ["debt", "borc", "borç", "bakiye"];
const BILL_WORDS = ["bill", "fatura", "faturala"];
const PICKUP_WORDS = ["pickup", "al", "teslim", "cikis", "çıkış"];
const ARRIVE_WORDS = ["arrive", "geldi", "gelis", "geliş", "giris", "giriş"];
const ALLERGY_WORDS = ["allergy", "alerji", "add-allergy"];
const ALLOW_WORDS = ["allow", "izin", "izinli", "yetkili", "add-pickup", "add-allow"];
const PARENT_WORDS = ["parent", "veli", "add-parent"];
const FEE_WORDS = ["fee", "ucret", "ücret", "set-fee"];
const PAY_WORDS = ["pay", "ode", "öde", "odeme", "ödeme"];
const LATE_WORDS = ["late", "gec", "geç", "kapanis", "kapanış", "set-late-fee", "set-late"];
const CHILD_WORDS = ["child", "cocuk", "çocuk", "kayit", "kayıt", "add", "add-child"];

interface Outcome {
  lines: string[];
  changed: boolean;
}

interface DataOption {
  path: string;
  rest: string[];
}

function takeDataOption(argv: string[]): DataOption {
  const index = argv.indexOf("--data");
  if (index === -1) {
    return { path: DEFAULT_DATA_FILE, rest: argv };
  }
  const value = argv[index + 1];
  if (value === undefined) {
    throw new Error("--data bir dosya adı ister.");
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
    return deserialize(readFileSync(path, "utf8"));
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

function findChildRecord(data: KresData, childId: number): ChildRecord {
  const child = data.children.find((c) => c.id === childId);
  if (child === undefined) {
    throw new RangeError(`Çocuk bulunamadı: ${childId}`);
  }
  return child;
}

function nameOf(data: KresData, childId: number): string {
  const child = data.children.find((c) => c.id === childId);
  return child === undefined ? `#${childId}` : child.name;
}

function listText(items: string[]): string {
  return items.length > 0 ? items.join(", ") : "-";
}

function addChild(data: KresData, name: string): number {
  const trimmed = name.trim();
  if (trimmed.length === 0) {
    throw new RangeError("Çocuk adı boş olamaz.");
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
  findChildRecord(data, childId);
  const trimmed = name.trim();
  if (trimmed.length === 0) {
    throw new RangeError("Veli adı boş olamaz.");
  }
  const id = data.nextParentId;
  data.nextParentId += 1;
  data.parents.push({ id, name: trimmed, childId });
  return id;
}

function addAllergy(data: KresData, childId: number, allergy: string): void {
  const child = findChildRecord(data, childId);
  const trimmed = allergy.trim();
  if (trimmed.length === 0) {
    throw new RangeError("Alerji adı boş olamaz.");
  }
  if (!child.allergies.includes(trimmed)) {
    child.allergies.push(trimmed);
  }
}

function addPickupPerson(data: KresData, childId: number, name: string): void {
  const child = findChildRecord(data, childId);
  const trimmed = name.trim();
  if (trimmed.length === 0) {
    throw new RangeError("İzinli kişi adı boş olamaz.");
  }
  if (!child.pickupPersons.includes(trimmed)) {
    child.pickupPersons.push(trimmed);
  }
}

// day undefined: records of all dates; otherwise only that day's records.
function showLines(data: KresData, day: string | undefined): string[] {
  const lines: string[] = [];
  if (data.children.length === 0) {
    lines.push("Kayıtlı çocuk yok.");
  }
  for (const c of data.children) {
    const parents = data.parents.filter((p) => p.childId === c.id).map((p) => p.name);
    lines.push(
      `${c.id}. ${c.name} | veliler: ${listText(parents)} | izinli: ${listText(c.pickupPersons)} | alerjiler: ${listText(c.allergies)}`,
    );
  }
  for (const a of data.arrivals) {
    if (day !== undefined && a.date !== day) {
      continue;
    }
    lines.push(`Geliş: ${nameOf(data, a.childId)} ${a.date ?? "tarihsiz"} ${a.time}`);
  }
  for (const p of data.pickups) {
    if (day !== undefined && p.date !== day) {
      continue;
    }
    lines.push(
      `Alış: ${nameOf(data, p.childId)}, ${p.collector} tarafından, ${p.date ?? "tarihsiz"} ${p.time}`,
    );
  }
  return lines;
}

function menuLines(data: KresData, menu: string[]): string[] {
  const lines: string[] = [];
  for (const child of data.children) {
    for (const allergy of child.allergies) {
      const needle = allergy.toLocaleLowerCase("tr");
      for (const item of menu) {
        if (item.toLocaleLowerCase("tr").includes(needle)) {
          lines.push(`${child.name} (${allergy}) dikkat: ${item}`);
        }
      }
    }
  }
  return lines;
}

function run(args: string[], data: KresData): Outcome {
  if (args.length === 0) {
    throw new Error(USAGE);
  }
  const cmd = args[0].toLocaleLowerCase("tr");
  const rest = args.slice(1);
  const attendance = new Attendance(data);
  const billing = new Billing(data);

  if (SHOW_WORDS.includes(cmd)) {
    const day = rest[0] === undefined ? undefined : checkDate(rest[0]);
    return { lines: showLines(data, day), changed: false };
  }

  if (MENU_WORDS.includes(cmd)) {
    const items = rest
      .join(",")
      .split(",")
      .map((s) => s.trim())
      .filter((s) => s.length > 0);
    if (items.length === 0) {
      throw new Error("Menü boş olamaz.");
    }
    const lines = menuLines(data, items);
    if (lines.length === 0) {
      return { lines: ["Alerji uyarısı yok."], changed: false };
    }
    return { lines, changed: false };
  }

  if (DEBT_WORDS.includes(cmd)) {
    const parentId = parseId(rest[0], "Veli numarası");
    return { lines: [debtLine(parentId, billing.debt(parentId))], changed: false };
  }

  if (BILL_WORDS.includes(cmd)) {
    const month = rest[0] ?? "";
    billing.bill(month);
    return { lines: [`${month} faturalandı.`], changed: true };
  }

  if (PICKUP_WORDS.includes(cmd)) {
    if (rest.length < 3) {
      throw new Error("Kullanım: pickup <çocukNo> <kişi> [tarih] <saat>");
    }
    const childId = parseId(rest[0], "Çocuk numarası");
    const time = rest[rest.length - 1];
    let nameEnd = rest.length - 1;
    let dateText: string | undefined = undefined;
    if (rest.length >= 4 && DATE_LIKE.test(rest[rest.length - 2])) {
      dateText = rest[rest.length - 2];
      nameEnd = rest.length - 2;
    }
    const collector = rest.slice(1, nameEnd).join(" ").trim();
    const day = dateText ?? todayDate();
    attendance.pickUp(childId, collector, time, day);
    const fee = billing.recordLateFee(childId, time);
    const lines = [
      `Alış: ${findChildRecord(data, childId).name}, ${collector} tarafından, ${day} ${time}`,
    ];
    if (fee > 0) {
      lines.push(`Geç alma ücreti: ${fee}`);
    }
    return { lines, changed: true };
  }

  if (ARRIVE_WORDS.includes(cmd)) {
    let date: string | undefined = undefined;
    let time: string;
    if (rest.length === 2) {
      time = rest[1];
    } else if (rest.length === 3) {
      date = rest[1];
      time = rest[2];
    } else {
      throw new Error("Kullanım: geliş <çocukNo> [tarih] <saat>");
    }
    const childId = parseId(rest[0], "Çocuk numarası");
    const day = date ?? todayDate();
    attendance.arrive(childId, time, day);
    return {
      lines: [`Geliş: ${findChildRecord(data, childId).name} ${day} ${time}`],
      changed: true,
    };
  }

  if (ALLERGY_WORDS.includes(cmd)) {
    const childId = parseId(rest[0], "Çocuk numarası");
    addAllergy(data, childId, rest.slice(1).join(" "));
    return { lines: ["Alerji kaydedildi."], changed: true };
  }

  if (ALLOW_WORDS.includes(cmd)) {
    const childId = parseId(rest[0], "Çocuk numarası");
    addPickupPerson(data, childId, rest.slice(1).join(" "));
    return { lines: ["İzinli kişi kaydedildi."], changed: true };
  }

  if (PARENT_WORDS.includes(cmd)) {
    const childId = parseId(rest[0], "Çocuk numarası");
    const parentId = addParent(data, childId, rest.slice(1).join(" "));
    return { lines: [`Veli eklendi: ${parentId}`], changed: true };
  }

  if (FEE_WORDS.includes(cmd)) {
    const childId = parseId(rest[0], "Çocuk numarası");
    billing.setMonthlyFee(childId, parseAmount(rest[1], "Aylık ücret"));
    return { lines: ["Aylık ücret kaydedildi."], changed: true };
  }

  if (PAY_WORDS.includes(cmd)) {
    const parentId = parseId(rest[0], "Veli numarası");
    billing.pay(parentId, parseAmount(rest[1], "Ödeme"));
    return { lines: [debtLine(parentId, billing.debt(parentId))], changed: true };
  }

  if (LATE_WORDS.includes(cmd)) {
    const perMinute = parseAmount(rest[0], "Dakika ücreti");
    billing.setLateFee(perMinute, rest[1] ?? "");
    return { lines: ["Geç alma ücreti kaydedildi."], changed: true };
  }

  if (CHILD_WORDS.includes(cmd)) {
    const id = addChild(data, rest.join(" "));
    return { lines: [`Çocuk eklendi: ${id}`], changed: true };
  }

  throw new Error(`Bilinmeyen komut: ${args[0]}\n${USAGE}`);
}

function debtLine(parentId: number, debt: number): string {
  return `${parentId} numaralı velinin borcu: ${debt}`;
}

function main(): void {
  try {
    const option = takeDataOption(process.argv.slice(2));
    const data = loadData(option.path);
    const outcome = run(option.rest, data);
    if (outcome.changed) {
      writeFileSync(option.path, serialize(data), "utf8");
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
