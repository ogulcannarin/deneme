export class NotFoundError extends Error {
  constructor(message = "not found") {
    super(message);
    this.name = "NotFoundError";
  }
}

interface Gig {
  name: string;
  capacity: number;
  attendees: string[];
}

export class GigService {
  private readonly gigs = new Map<number, Gig>();
  private nextId = 1;

  createGig(name: string, capacity: number): number {
    if (typeof name !== "string" || name.trim() === "") {
      throw new RangeError("name must not be blank");
    }
    if (typeof capacity !== "number" || !Number.isInteger(capacity) || capacity < 1) {
      throw new RangeError("capacity must be an integer >= 1");
    }
    const id = this.nextId;
    this.nextId += 1;
    this.gigs.set(id, { name, capacity, attendees: [] });
    return id;
  }

  book(gigId: number, person: string): void {
    const gig = this.find(gigId);
    if (typeof person !== "string" || person === "") {
      throw new RangeError("person must not be empty");
    }
    if (gig.attendees.includes(person)) {
      throw new RangeError("person already booked");
    }
    if (gig.attendees.length >= gig.capacity) {
      throw new RangeError("gig is full");
    }
    gig.attendees.push(person);
  }

  cancel(gigId: number, person: string): void {
    const gig = this.find(gigId);
    const idx = typeof person === "string" ? gig.attendees.indexOf(person) : -1;
    if (idx < 0) {
      throw new RangeError("person is not booked");
    }
    gig.attendees.splice(idx, 1);
  }

  info(gigId: number): { name: string; capacity: number; remaining: number; attendees: string[] } {
    const gig = this.find(gigId);
    return {
      name: gig.name,
      capacity: gig.capacity,
      remaining: gig.capacity - gig.attendees.length,
      attendees: [...gig.attendees],
    };
  }

  private find(gigId: number): Gig {
    const gig = this.gigs.get(gigId);
    if (gig === undefined) {
      throw new NotFoundError("gig not found");
    }
    return gig;
  }
}
