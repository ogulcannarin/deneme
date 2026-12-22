export class CardError extends Error {}

export type Level = 'bronz' | 'gumus' | 'altin';

interface Purchase {
  day: number;
  amount: number;
}

interface Earned {
  day: number;
  remaining: number;
}

const WINDOW_DAYS = 29;
const POINT_LIFE_DAYS = 90;
const MIN_REDEEM = 20;
const KURUS_PER_POINT = 50;
const UNIT_KURUS = 1000;

export class CoffeeCard {
  private purchases: Purchase[] = [];
  private earned: Earned[] = [];
  private lastDay: number | undefined = undefined;

  private checkDay(day: number): void {
    if (!Number.isInteger(day)) {
      throw new CardError('gün tam sayı olmalı');
    }
    if (this.lastDay !== undefined && day < this.lastDay) {
      throw new CardError('gün geri gidemez');
    }
  }

  private levelFor(day: number): Level {
    let total = 0;
    for (const p of this.purchases) {
      if (p.day >= day - WINDOW_DAYS && p.day <= day) {
        total += p.amount;
      }
    }
    if (total >= 50000) return 'altin';
    if (total >= 20000) return 'gumus';
    return 'bronz';
  }

  private isValid(e: Earned, day: number): boolean {
    return day - e.day < POINT_LIFE_DAYS;
  }

  purchase(day: number, amount: number): number {
    if (!Number.isInteger(amount) || amount <= 0) {
      throw new CardError('tutar pozitif tam sayı olmalı');
    }
    this.checkDay(day);

    const level = this.levelFor(day);
    const units = Math.floor(amount / UNIT_KURUS);
    const rate = level === 'altin' ? 3 : level === 'gumus' ? 2 : 1;
    const pts = units * rate;

    this.purchases.push({ day, amount });
    if (pts > 0) {
      this.earned.push({ day, remaining: pts });
    }
    this.lastDay = day;
    return pts;
  }

  redeem(day: number, points: number): number {
    if (!Number.isInteger(points) || points < MIN_REDEEM) {
      throw new CardError('en az 20 tam puan harcanabilir');
    }
    this.checkDay(day);

    let available = 0;
    for (const e of this.earned) {
      if (this.isValid(e, day)) {
        available += e.remaining;
      }
    }
    if (points > available) {
      throw new CardError('yetersiz geçerli puan');
    }

    let need = points;
    for (const e of this.earned) {
      if (need === 0) break;
      if (!this.isValid(e, day) || e.remaining === 0) continue;
      const take = Math.min(e.remaining, need);
      e.remaining -= take;
      need -= take;
    }

    this.lastDay = day;
    return points * KURUS_PER_POINT;
  }

  points(day: number): number {
    this.checkDay(day);
    let total = 0;
    for (const e of this.earned) {
      if (this.isValid(e, day)) {
        total += e.remaining;
      }
    }
    this.lastDay = day;
    return total;
  }

  level(day: number): Level {
    this.checkDay(day);
    const lvl = this.levelFor(day);
    this.lastDay = day;
    return lvl;
  }
}
