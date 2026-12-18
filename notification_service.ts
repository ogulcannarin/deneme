export interface NotificationRecord {
  userId: string;
  event: string;
  orderId: string;
}

export class NotificationService {
  private readonly records: NotificationRecord[] = [];

  notify(userId: string, event: string, orderId: string): void {
    this.records.push({ userId, event, orderId });
  }

  list(userId: string): NotificationRecord[] {
    return this.records.filter((r) => r.userId === userId).map((r) => ({ ...r }));
  }
}
