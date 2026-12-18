export class UserService {
  private readonly users = new Map<string, { userId: string; password: string }>();
  private seq = 0;

  register(email: string, password: string): { userId: string } {
    if (this.users.has(email)) {
      throw new Error(`email already registered: ${email}`);
    }
    this.seq += 1;
    const userId = `usr-${this.seq}`;
    this.users.set(email, { userId, password });
    return { userId };
  }

  login(email: string, password: string): { userId: string } {
    const record = this.users.get(email);
    if (record === undefined || record.password !== password) {
      throw new Error('invalid email or password');
    }
    return { userId: record.userId };
  }
}
