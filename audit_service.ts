export interface AuditEvent {
  event: string;
  details: Record<string, unknown>;
}

export class AuditService {
  private readonly events: AuditEvent[] = [];

  record(event: string, details: Record<string, unknown>): void {
    this.events.push({ event, details: { ...details } });
  }

  list(): AuditEvent[] {
    return this.events.map((e) => ({ event: e.event, details: { ...e.details } }));
  }
}
