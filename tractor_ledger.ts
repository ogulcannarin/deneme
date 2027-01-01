export type Loan = {
  id: number;
  name: string;
  date: string;
  isMember: boolean;
  handover: number;
  returned: boolean;
  hours: number;
  debt: number;
  paid: number;
};

export type DebtLine = { loanId: number; name: string; remaining: number };

function roundValue(x: number): number {
  return Math.round(x * 1e6) / 1e6;
}

function checkReading(value: number, label: string): void {
  if (typeof value !== "number" || !Number.isFinite(value)) {
    throw new RangeError(`${label} must be a finite number`);
  }
}

export class Ledger {
  loans: Loan[];
  memberRate: number;
  nonMemberRate: number;
  nextId: number;

  constructor() {
    this.loans = [];
    this.memberRate = 0;
    this.nonMemberRate = 0;
    this.nextId = 1;
  }

  static fromText(text: string): Ledger {
    const ledger = new Ledger();
    if (text.trim() === "") {
      return ledger;
    }
    const data = JSON.parse(text) as Partial<{
      memberRate: number;
      nonMemberRate: number;
      nextId: number;
      loans: Loan[];
    }>;
    ledger.memberRate = typeof data.memberRate === "number" ? data.memberRate : 0;
    ledger.nonMemberRate = typeof data.nonMemberRate === "number" ? data.nonMemberRate : 0;
    ledger.loans = Array.isArray(data.loans) ? data.loans : [];
    ledger.nextId = typeof data.nextId === "number" ? data.nextId : ledger.loans.length + 1;
    return ledger;
  }

  toText(): string {
    return JSON.stringify(
      {
        memberRate: this.memberRate,
        nonMemberRate: this.nonMemberRate,
        nextId: this.nextId,
        loans: this.loans,
      },
      null,
      2,
    );
  }

  setRates(memberRate: number, nonMemberRate: number): void {
    checkReading(memberRate, "member rate");
    checkReading(nonMemberRate, "non-member rate");
    if (memberRate < 0 || nonMemberRate < 0) {
      throw new RangeError("rates must not be negative");
    }
    this.memberRate = memberRate;
    this.nonMemberRate = nonMemberRate;
  }

  takeTractor(name: string, date: string, isMember: boolean, handoverReading: number): number {
    const cleanName = name.trim();
    if (cleanName === "") {
      throw new Error("name is required");
    }
    if (!/^\d{4}-\d{2}-\d{2}$/.test(date)) {
      throw new Error("date must be YYYY-MM-DD");
    }
    checkReading(handoverReading, "handover reading");
    if (this.loans.some((loan) => !loan.returned)) {
      throw new Error("traktör dışarıda: önce önceki kullanım geri getirilmeli");
    }
    const loan: Loan = {
      id: this.nextId,
      name: cleanName,
      date,
      isMember,
      handover: handoverReading,
      returned: false,
      hours: 0,
      debt: 0,
      paid: 0,
    };
    this.loans.push(loan);
    this.nextId += 1;
    return loan.id;
  }

  returnTractor(loanId: number, returnReading: number): number {
    const loan = this.findLoan(loanId);
    if (loan.returned) {
      throw new Error(`loan ${loanId} already returned`);
    }
    checkReading(returnReading, "return reading");
    if (returnReading < loan.handover) {
      throw new RangeError("iade okuması alış okumasından küçük olamaz");
    }
    const hours = roundValue(returnReading - loan.handover);
    const rate = loan.isMember ? this.memberRate : this.nonMemberRate;
    loan.hours = hours;
    loan.debt = roundValue(hours * rate);
    loan.returned = true;
    return hours;
  }

  pay(loanId: number, amount: number): number {
    const loan = this.findLoan(loanId);
    checkReading(amount, "payment");
    if (amount <= 0) {
      throw new RangeError("payment must be positive");
    }
    const remaining = this.remainingDebt(loanId);
    if (amount > remaining) {
      throw new RangeError("payment is more than the remaining debt");
    }
    loan.paid = roundValue(loan.paid + amount);
    return loan.paid;
  }

  remainingDebt(loanId: number): number {
    const loan = this.findLoan(loanId);
    if (!loan.returned) {
      return 0;
    }
    return roundValue(Math.max(0, loan.debt - loan.paid));
  }

  personDebt(name: string): number {
    let total = 0;
    for (const loan of this.loans) {
      if (loan.name === name) {
        total += this.remainingDebt(loan.id);
      }
    }
    return roundValue(total);
  }

  loansWithDebt(): DebtLine[] {
    const lines: DebtLine[] = [];
    for (const loan of this.loans) {
      const remaining = this.remainingDebt(loan.id);
      if (loan.returned && remaining > 0) {
        lines.push({ loanId: loan.id, name: loan.name, remaining });
      }
    }
    return lines;
  }

  private findLoan(loanId: number): Loan {
    const loan = this.loans.find((item) => item.id === loanId);
    if (loan === undefined) {
      throw new Error(`no loan ${loanId}`);
    }
    return loan;
  }
}
