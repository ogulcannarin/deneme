export class Person {
  readonly id: number;
  readonly name: string;
  readonly phone: string;

  constructor(id: number, name: string, phone: string) {
    if (typeof id !== 'number' || !Number.isInteger(id) || id < 1) {
      throw new RangeError('id must be an integer >= 1');
    }
    if (typeof name !== 'string' || name.trim() === '' || /[|\r\n]/.test(name)) {
      throw new RangeError('invalid name');
    }
    if (typeof phone !== 'string' || !/^\+?\d{7,15}$/.test(phone)) {
      throw new RangeError('invalid phone');
    }
    this.id = id;
    this.name = name;
    this.phone = phone;
  }
}
