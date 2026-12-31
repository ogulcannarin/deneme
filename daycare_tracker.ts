import { existsSync, readFileSync, writeFileSync } from "node:fs";
import { deserialize, emptyData, isTime, serialize, type KresData } from "./storage.ts";
import { Registry, findChild } from "./children_parents.ts";
import { Attendance } from "./attendance.ts";
import { menuAllergyCheck } from "./allergies_menu.ts";
import { Billing } from "./billing.ts";

const DEFAULT_DATA_FILE = "kres_kayitlari.json";
const USAGE = "Kullanım: node daycare_tracker.ts [--data <dosya>] <komut> ...";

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

function nameOf(data: KresData, childId: number): string {
  const child = data.children.find((c) => c.id === childId);
  return child === undefined ? `#${childId}` : child.name;
}

function listText(items: string[]): string {
  return items.length > 0 ? items.join(", ") : "-";
}

function showLines(data: KresData): string[] {
  const registry = new Registry(data);
  const lines: string[] = [];
  const listing = registry.listAll();
  if (listing.length === 0) {
    lines.push("Kayıtlı çocuk yok.");
  }
  for (const c of listing) {
    lines.push(
      `${c.id}. ${c.name} | veliler: ${listText(c.parents)} | izinli: ${listText(c.pickupPersons)} | alerjiler: ${listText(c.allergies)}`,
    );
  }
  for (const a of data.arrivals) {
    lines.push(`Geliş: ${nameOf(data, a.childId)} ${a.time}`);
  }
  for (const p of data.pickups) {
    lines.push(`Alış: ${nameOf(data, p.childId)} by ${p.collector} ${p.time}`);
  }
  return lines;
}

function run(args: string[], data: KresData): Outcome {
  if (args.length === 0) {
    throw new Error(USAGE);
  }
  const cmd = args[0].toLocaleLowerCase("tr");
  const rest = args.slice(1);
  const registry = new Registry(data);
  const attendance = new Attendance(data);
  const billing = new Billing(data);

  if (SHOW_WORDS.includes(cmd)) {
    return { lines: showLines(data), changed: false };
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
    const matches = menuAllergyCheck(registry, items);
    if (matches.length === 0) {
      return { lines: ["Alerji uyarısı yok."], changed: false };
    }
    return {
      lines: matches.map((m) => `${m.childName} (${m.allergy}) dikkat: ${m.menuItem}`),
      changed: false,
    };
  }

  if (DEBT_WORDS.includes(cmd)) {
    const parentId = parseId(rest[0], "Veli numarası");
    return { lines: [`debt of parent ${parentId}: ${billing.debt(parentId)}`], changed: false };
  }

  if (BILL_WORDS.includes(cmd)) {
    const month = rest[0] ?? "";
    billing.bill(month);
    return { lines: [`${month} faturalandı.`], changed: true };
  }

  if (PICKUP_WORDS.includes(cmd)) {
    if (rest.length < 3) {
      throw new Error("Kullanım: pickup <çocukNo> <kişi> <saat>");
    }
    const childId = parseId(rest[0], "Çocuk numarası");
    const time = rest[rest.length - 1];
    const collector = rest.slice(1, -1).join(" ");
    attendance.pickUp(childId, collector, time);
    const fee = billing.recordLateFee(childId, time);
    const lines = [`${findChild(data, childId).name} by ${collector.trim()} ${time}`];
    if (fee > 0) {
      lines.push(`Geç alma ücreti: ${fee}`);
    }
    return { lines, changed: true };
  }

  if (ARRIVE_WORDS.includes(cmd)) {
    if (rest.length !== 2) {
      throw new Error("Kullanım: geliş <çocukNo> <saat>");
    }
    const childId = parseId(rest[0], "Çocuk numarası");
    attendance.arrive(childId, rest[1]);
    return { lines: [`${findChild(data, childId).name} ${rest[1]}`], changed: true };
  }

  if (ALLERGY_WORDS.includes(cmd)) {
    const childId = parseId(rest[0], "Çocuk numarası");
    registry.addAllergy(childId, rest.slice(1).join(" "));
    return { lines: ["Alerji kaydedildi."], changed: true };
  }

  if (ALLOW_WORDS.includes(cmd)) {
    const childId = parseId(rest[0], "Çocuk numarası");
    registry.addPickupPerson(childId, rest.slice(1).join(" "));
    return { lines: ["İzinli kişi kaydedildi."], changed: true };
  }

  if (PARENT_WORDS.includes(cmd)) {
    const childId = parseId(rest[0], "Çocuk numarası");
    const parentId = registry.addParent(childId, rest.slice(1).join(" "));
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
    return { lines: [`debt of parent ${parentId}: ${billing.debt(parentId)}`], changed: true };
  }

  if (LATE_WORDS.includes(cmd)) {
    const perMinute = parseAmount(rest[0], "Dakika ücreti");
    billing.setLateFee(perMinute, rest[1] ?? "");
    return { lines: ["Geç alma ücreti kaydedildi."], changed: true };
  }

  if (CHILD_WORDS.includes(cmd)) {
    const id = registry.addChild(rest.join(" "));
    return { lines: [`Çocuk eklendi: ${id}`], changed: true };
  }

  // Shape fallbacks for a command word that is not in the lists above.
  if (args.length === 2) {
    const id = registry.addChild(args[1]);
    return { lines: [`Çocuk eklendi: ${id}`], changed: true };
  }
  if (args.length === 3 && isTime(args[2])) {
    const childId = parseId(args[1], "Çocuk numarası");
    attendance.arrive(childId, args[2]);
    return { lines: [`${findChild(data, childId).name} ${args[2]}`], changed: true };
  }

  throw new Error(`Bilinmeyen komut: ${args[0]}\n${USAGE}`);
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
