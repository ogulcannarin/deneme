import { readFileSync, writeFileSync, existsSync } from "node:fs";
import { Ledger } from "./tractor_ledger.ts";

function fail(message: string): void {
  console.error(message);
  process.exitCode = 2;
}

function toNumber(text: string, label: string): number {
  const n = Number(text.trim().replace(",", "."));
  if (text.trim() === "" || !Number.isFinite(n)) {
    throw new RangeError(`${label} must be a number`);
  }
  return n;
}

function toLoanId(text: string): number {
  const n = toNumber(text, "loan number");
  if (!Number.isInteger(n)) {
    throw new RangeError("loan number must be a whole number");
  }
  return n;
}

function command(text: string): string {
  const t = text.trim().toLocaleLowerCase("tr").replace(/[\s_-]/g, "");
  if (["take", "alis", "al", "taketractor"].includes(t)) return "take";
  if (["return", "iade", "getir", "returntractor"].includes(t)) return "return";
  if (["rates", "rate", "setrates", "ucret", "ucretler"].includes(t)) return "rates";
  if (["pay", "ode", "odeme"].includes(t)) return "pay";
  if (["debts", "debt", "borc", "borclar"].includes(t)) return "debts";
  return "";
}

function membership(text: string): boolean {
  const t = text.trim().toLocaleLowerCase("tr");
  if (["member", "uye", "üye", "yes", "evet"].includes(t)) return true;
  if (["nonmember", "non-member", "non_member", "uyeolmayan", "üyeolmayan", "uyedegil", "üyedeğil", "no", "hayir", "hayır"].includes(t.replace(/\s+/g, ""))) {
    return false;
  }
  throw new Error("membership must be member or nonmember");
}

function loadLedger(path: string): Ledger {
  if (existsSync(path)) {
    return Ledger.fromText(readFileSync(path, "utf8"));
  }
  return new Ledger();
}

function run(args: string[]): void {
  const file = args[0];
  const cmd = command(args[1]);
  const rest = args.slice(2);
  const ledger = loadLedger(file);

  if (cmd === "take" && rest.length === 4) {
    const id = ledger.takeTractor(rest[0], rest[1], membership(rest[2]), toNumber(rest[3], "handover reading"));
    writeFileSync(file, ledger.toText(), "utf8");
    console.log(`loan ${id} ${rest[0].trim()} ${rest[1]} handover ${toNumber(rest[3], "handover reading")}`);
    return;
  }

  if (cmd === "return" && rest.length === 2) {
    const id = toLoanId(rest[0]);
    const hours = ledger.returnTractor(id, toNumber(rest[1], "return reading"));
    writeFileSync(file, ledger.toText(), "utf8");
    console.log(`returned loan ${id} hours ${hours} debt ${ledger.remainingDebt(id)}`);
    return;
  }

  if (cmd === "rates" && rest.length === 2) {
    ledger.setRates(toNumber(rest[0], "member rate"), toNumber(rest[1], "non-member rate"));
    writeFileSync(file, ledger.toText(), "utf8");
    console.log(`rates member ${ledger.memberRate} nonmember ${ledger.nonMemberRate}`);
    return;
  }

  if (cmd === "pay" && rest.length === 2) {
    const id = toLoanId(rest[0]);
    const total = ledger.pay(id, toNumber(rest[1], "payment"));
    writeFileSync(file, ledger.toText(), "utf8");
    console.log(`total paid ${total}`);
    console.log(`remaining ${ledger.remainingDebt(id)}`);
    return;
  }

  if (cmd === "debts" && rest.length === 0) {
    const names: string[] = [];
    for (const loan of ledger.loans) {
      if (loan.returned && !names.includes(loan.name)) {
        names.push(loan.name);
      }
    }
    let printed = false;
    for (const name of names) {
      const total = ledger.personDebt(name);
      if (total <= 0) continue;
      for (const loan of ledger.loans) {
        if (loan.name === name && loan.returned && ledger.remainingDebt(loan.id) > 0) {
          console.log(`loan ${loan.id} ${name} hours ${loan.hours} debt ${loan.debt}`);
        }
      }
      console.log(`${name} total remaining ${total}`);
      printed = true;
    }
    if (!printed) {
      console.log("no debts");
    }
    return;
  }

  throw new Error(
    "usage: tractor_tracker.ts <file>.json take <name> <date> <member|nonmember> <reading> | return <loan> <reading> | rates <member> <nonmember> | pay <loan> <amount> | debts",
  );
}

function main(args: string[]): void {
  if (args.length < 2) {
    fail("usage: tractor_tracker.ts <file>.json <command> ...");
    return;
  }
  try {
    run(args);
  } catch (error) {
    fail(error instanceof Error ? error.message : String(error));
  }
}

main(process.argv.slice(2));
