export class NotFoundError extends Error {}

interface Gig {
  name: string;
  capacity: number;
  attendees: string[];
}

export class GigService {
  private gigs: Map<number, Gig> = new Map();
  private nextId: number = 1;

  createGig(name: string, capacity: number): number {
    if (typeof name !== 'string' || name.trim() === '') {
      throw new RangeError('name must not be empty');
    }
    if (typeof capacity !== 'number' || !Number.isInteger(capacity) || capacity < 1) {
      throw new RangeError('capacity must be an integer >= 1');
    }
    const id = this.nextId;
    this.nextId += 1;
    this.gigs.set(id, { name, capacity, attendees: [] });
    return id;
  }

  private getGig(gigId: number): Gig {
    const gig = this.gigs.get(gigId);
    if (gig === undefined) {
      throw new NotFoundError('gig not found');
    }
    return gig;
  }

  book(gigId: number, person: string): void {
    const gig = this.getGig(gigId);
    if (typeof person !== 'string' || person.trim() === '') {
      throw new RangeError('person must not be empty');
    }
    if (gig.attendees.length >= gig.capacity) {
      throw new RangeError('gig is full');
    }
    if (gig.attendees.includes(person)) {
      throw new RangeError('person already booked');
    }
    gig.attendees.push(person);
  }

  cancel(gigId: number, person: string): void {
    const gig = this.getGig(gigId);
    const index = gig.attendees.indexOf(person);
    if (index === -1) {
      throw new RangeError('person is not booked');
    }
    gig.attendees = gig.attendees.filter((_, i) => i !== index);
  }

  info(gigId: number): { name: string; capacity: number; remaining: number; attendees: string[] } {
    const gig = this.getGig(gigId);
    return {
      name: gig.name,
      capacity: gig.capacity,
      remaining: gig.capacity - gig.attendees.length,
      attendees: gig.attendees.slice(),
    };
  }
}
