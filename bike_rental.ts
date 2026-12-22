export class RentalError extends Error {}

interface StationState {
  capacity: number;
  bikes: string[];
}

interface UserState {
  bike: string | null;
  rentMinute: number;
  lastDrop: number | null;
  chainT: number;
  chainPaid: number;
  balance: number;
}

function feeFor(t: number): number {
  if (t <= 30) {
    return 0;
  }
  const blocks = Math.ceil((t - 30) / 15);
  let fee = Math.min(blocks * 750, 6000);
  if (t > 120) {
    fee += 2500;
  }
  return fee;
}

export class BikeRental {
  private readonly stations = new Map<string, StationState>();
  private readonly users = new Map<string, UserState>();

  constructor(stations: Record<string, { capacity: number; bikes: string[] }>) {
    const seen = new Set<string>();
    const names = Object.keys(stations);
    for (const name of names) {
      const s = stations[name];
      if (s.bikes.length > s.capacity) {
        throw new RentalError(`station ${name} exceeds capacity`);
      }
      for (const b of s.bikes) {
        if (seen.has(b)) {
          throw new RentalError(`duplicate bike ${b}`);
        }
        seen.add(b);
      }
    }
    for (const name of names) {
      const s = stations[name];
      this.stations.set(name, { capacity: s.capacity, bikes: [...s.bikes] });
    }
  }

  rent(user: string, station: string, minute: number): string {
    const st = this.stations.get(station);
    if (st === undefined) {
      throw new RentalError(`unknown station ${station}`);
    }
    if (st.bikes.length === 0) {
      throw new RentalError(`station ${station} is empty`);
    }
    const u = this.users.get(user);
    if (u !== undefined && u.bike !== null) {
      throw new RentalError(`user ${user} already has a bike`);
    }
    let chainT = 0;
    let chainPaid = 0;
    if (u !== undefined && u.lastDrop !== null) {
      if (minute < u.lastDrop) {
        throw new RentalError('rent minute before last drop-off');
      }
      if (minute - u.lastDrop <= 10) {
        chainT = u.chainT;
        chainPaid = u.chainPaid;
      }
    }
    const bike = [...st.bikes].sort()[0];
    st.bikes = st.bikes.filter((b) => b !== bike);
    this.users.set(user, {
      bike,
      rentMinute: minute,
      lastDrop: u?.lastDrop ?? null,
      chainT,
      chainPaid,
      balance: u?.balance ?? 0,
    });
    return bike;
  }

  giveBack(user: string, station: string, minute: number): number {
    const u = this.users.get(user);
    if (u === undefined || u.bike === null) {
      throw new RentalError(`user ${user} has no bike`);
    }
    const st = this.stations.get(station);
    if (st === undefined) {
      throw new RentalError(`unknown station ${station}`);
    }
    if (st.bikes.length >= st.capacity) {
      throw new RentalError(`station ${station} is full`);
    }
    if (minute < u.rentMinute) {
      throw new RentalError('drop-off before rental minute');
    }
    const newT = u.chainT + (minute - u.rentMinute);
    const fee = feeFor(newT);
    const pay = fee - u.chainPaid;
    st.bikes = [...st.bikes, u.bike];
    u.bike = null;
    u.chainT = newT;
    u.chainPaid = fee;
    u.lastDrop = minute;
    u.balance += pay;
    return pay;
  }

  bikesAt(station: string): string[] {
    const st = this.stations.get(station);
    if (st === undefined) {
      throw new RentalError(`unknown station ${station}`);
    }
    return [...st.bikes].sort();
  }

  balance(user: string): number {
    return this.users.get(user)?.balance ?? 0;
  }
}
