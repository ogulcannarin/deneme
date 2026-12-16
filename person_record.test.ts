import { describe, it, expect } from 'vitest';
import { Person } from './person_record';
import { NotFoundError, PersonRepo } from './person_repo';
import { PersonService } from './person_service';

const PH1 = '+905550000001';
const PH2 = '+905550000002';
const PH3 = '+905550000003';

describe('Person', () => {
  it('Person kurucusu id, name, phone alanlarını verilen değerlerle tutar', () => {
    const x = new Person(3, 'Ali', PH1);
    expect(x.id).toBe(3);
    expect(x.name).toBe('Ali');
    expect(x.phone).toBe(PH1);
  });

  it('Person id 0, -1 veya 1.5 ile RangeError fırlatır', () => {
    for (const bad of [0, -1, 1.5]) {
      expect(() => new Person(bad, 'Ali', PH1)).toThrow(RangeError);
    }
  });

  it('Person id 1 ile kabul edilir', () => {
    expect(new Person(1, 'Ali', PH1).id).toBe(1);
  });

  it("Person boş, yalnız boşluklu, '|' içeren veya satır sonu içeren adla RangeError fırlatır", () => {
    for (const bad of ['', '   ', 'a|b', 'a\nb']) {
      expect(() => new Person(1, bad, PH1)).toThrow(RangeError);
    }
  });

  it("Person tek karakterli 'A' adıyla kabul edilir", () => {
    expect(new Person(1, 'A', PH1).name).toBe('A');
  });

  it("Person telefonu '+' olmadan veya '+' ile birlikte 7 ve 15 rakamlı olduğunda kabul eder", () => {
    for (const ph of ['1234567', '+1234567', '123456789012345', '+123456789012345']) {
      expect(new Person(1, 'Ali', ph).phone).toBe(ph);
    }
  });

  it('Person 6 veya 16 rakamlı ya da rakam dışı karakter içeren telefonla RangeError fırlatır', () => {
    for (const bad of ['123456', '+123456', '1234567890123456', '+1234567890123456', '+', '+12 3456789', '12-3456789', '+12345678a']) {
      expect(() => new Person(1, 'Ali', bad)).toThrow(RangeError);
    }
  });
});

describe('PersonRepo', () => {
  it('PersonRepo.add kaydı saklar ve get ile geri verir', () => {
    const repo = new PersonRepo();
    repo.add(new Person(1, 'Ali', PH1));
    expect(repo.get(1).name).toBe('Ali');
    expect(repo.get(1).phone).toBe(PH1);
  });

  it("PersonRepo.add aynı id'li ikinci kayıtta RangeError fırlatır", () => {
    const repo = new PersonRepo();
    repo.add(new Person(1, 'Ali', PH1));
    expect(() => repo.add(new Person(1, 'Veli', PH2))).toThrow(RangeError);
  });

  it('PersonRepo.get olmayan id için NotFoundError fırlatır', () => {
    const repo = new PersonRepo();
    expect(() => repo.get(5)).toThrow(NotFoundError);
  });

  it("PersonRepo.update aynı id'li kaydı yeni değerlerle değiştirir", () => {
    const repo = new PersonRepo();
    repo.add(new Person(1, 'Ali', PH1));
    repo.update(new Person(1, 'Veli', PH2));
    expect(repo.get(1).name).toBe('Veli');
    expect(repo.get(1).phone).toBe(PH2);
  });

  it("PersonRepo.update olmayan id için NotFoundError fırlatır", () => {
    const repo = new PersonRepo();
    expect(() => repo.update(new Person(9, 'Veli', PH2))).toThrow(NotFoundError);
  });

  it('PersonRepo.remove kaydı siler', () => {
    const repo = new PersonRepo();
    repo.add(new Person(1, 'Ali', PH1));
    repo.remove(1);
    expect(repo.all().length).toBe(0);
    expect(() => repo.get(1)).toThrow(NotFoundError);
  });

  it('PersonRepo.remove olmayan id için NotFoundError fırlatır', () => {
    const repo = new PersonRepo();
    expect(() => repo.remove(4)).toThrow(NotFoundError);
  });

  it('PersonRepo.all kayıtları id sırasıyla döndürür', () => {
    const repo = new PersonRepo();
    repo.add(new Person(3, 'Can', PH3));
    repo.add(new Person(1, 'Ali', PH1));
    repo.add(new Person(2, 'Veli', PH2));
    expect(repo.all().map((p) => p.id)).toEqual([1, 2, 3]);
  });

  it('PersonRepo.dump satırları id|name|phone biçiminde, id sırasıyla, \n ile birleştirir ve sonda satır sonu koymaz', () => {
    const repo = new PersonRepo();
    repo.add(new Person(2, 'Ayşe', PH2));
    repo.add(new Person(1, 'Ali', PH1));
    expect(repo.dump()).toBe('1|Ali|' + PH1 + '\n2|Ayşe|' + PH2);
  });

  it("Boş PersonRepo.dump '' döndürür", () => {
    expect(new PersonRepo().dump()).toBe('');
  });

  it('PersonRepo.load dump çıktısını geri okur', () => {
    const repo = new PersonRepo();
    repo.add(new Person(1, 'Ali', PH1));
    repo.add(new Person(2, 'Ayşe', PH2));
    const back = PersonRepo.load(repo.dump());
    expect(back.all().map((p) => [p.id, p.name, p.phone])).toEqual([
      [1, 'Ali', PH1],
      [2, 'Ayşe', PH2],
    ]);
  });

  it("PersonRepo.load '' ile boş depo verir", () => {
    expect(PersonRepo.load('').all().length).toBe(0);
  });

  it('PersonRepo.load 3 alanı olmayan satırda RangeError fırlatır', () => {
    expect(() => PersonRepo.load('1|Ali')).toThrow(RangeError);
    expect(() => PersonRepo.load('1|Ali|' + PH1 + '|x')).toThrow(RangeError);
  });

  it('PersonRepo.load tam sayı olmayan id\'de RangeError fırlatır', () => {
    expect(() => PersonRepo.load('x|Ali|' + PH1)).toThrow(RangeError);
    expect(() => PersonRepo.load('1.5|Ali|' + PH1)).toThrow(RangeError);
  });

  it('PersonRepo.load geçersiz kayıtta (boş ad) RangeError fırlatır', () => {
    expect(() => PersonRepo.load('1||' + PH1)).toThrow(RangeError);
  });

  it("PersonRepo.load tekrar eden id'de RangeError fırlatır", () => {
    expect(() => PersonRepo.load('1|Ali|' + PH1 + '\n1|Veli|' + PH2)).toThrow(RangeError);
  });

  it('PersonRepo.load sonunda satır sonu olan metni RangeError ile reddeder', () => {
    expect(() => PersonRepo.load('1|Ali|' + PH1 + '\n')).toThrow(RangeError);
  });

  it('NotFoundError, Error\'dan türeyen dışa aktarılmış bir sınıftır', () => {
    const e = new NotFoundError();
    expect(e).toBeInstanceOf(Error);
    expect(e).toBeInstanceOf(NotFoundError);
  });
});

describe('PersonService', () => {
  it('PersonService, kurucuya verilen depoyu herkese açık repo alanında tutar', () => {
    const repo = new PersonRepo();
    const s = new PersonService(repo);
    expect(s.repo).toBe(repo);
  });

  it("PersonService.register boş depoda id 1 verir", () => {
    const s = new PersonService(new PersonRepo());
    expect(s.register('Ali', PH1).id).toBe(1);
  });

  it("PersonService.register yeni id'yi en büyük id + 1 yapar ve kaydı depoya ekler", () => {
    const s = new PersonService(new PersonRepo());
    s.register('Ali', PH1);
    s.register('Ayşe', PH2);
    s.repo.remove(1);
    const p = s.register('Mehmet', PH3);
    expect(p.id).toBe(3);
    expect(s.repo.get(3).name).toBe('Mehmet');
  });

  it('PersonService.register kayıtlı telefonla RangeError fırlatır', () => {
    const s = new PersonService(new PersonRepo());
    s.register('Ali', PH1);
    expect(() => s.register('Ayşe', PH1)).toThrow(RangeError);
  });

  it('PersonService.register adı verildiği gibi, baştaki boşluklar dahil saklar', () => {
    const s = new PersonService(new PersonRepo());
    expect(s.register(' Ali', PH1).name).toBe(' Ali');
  });

  it('PersonService.rename adı değiştirir ve güncel kişiyi döndürür', () => {
    const s = new PersonService(new PersonRepo());
    const p = s.register('Ali', PH1);
    const r = s.rename(p.id, 'Veli');
    expect(r.name).toBe('Veli');
    expect(r.phone).toBe(PH1);
    expect(s.repo.get(p.id).name).toBe('Veli');
  });

  it('PersonService.rename olmayan id için NotFoundError fırlatır', () => {
    const s = new PersonService(new PersonRepo());
    expect(() => s.rename(7, 'Veli')).toThrow(NotFoundError);
  });

  it('PersonService.rename geçersiz adla RangeError fırlatır', () => {
    const s = new PersonService(new PersonRepo());
    const p = s.register('Ali', PH1);
    expect(() => s.rename(p.id, '  ')).toThrow(RangeError);
    expect(() => s.rename(p.id, 'a|b')).toThrow(RangeError);
  });

  it("PersonService.search ön ek ile başlayan adları büyük/küçük harf duyarsız bulur", () => {
    const s = new PersonService(new PersonRepo());
    s.register('Ahmet', PH1);
    s.register('Ali', PH2);
    s.register('Zeki', PH3);
    const ids = s.search('AL').map((p) => p.id).sort();
    expect(ids).toEqual([2]);
    expect(s.search('ah').map((p) => p.id)).toEqual([1]);
  });

  it("PersonService.search sonuçları ada, eşitlikte id'ye göre sıralar", () => {
    const s = new PersonService(new PersonRepo());
    s.repo.add(new Person(1, 'Alp', PH1));
    s.repo.add(new Person(2, 'Ali', PH2));
    s.repo.add(new Person(3, 'Ali', PH3));
    expect(s.search('al').map((p) => p.id)).toEqual([2, 3, 1]);
  });

  it('PersonService.search boş ön ek ile tüm kişileri ada ve id\'ye göre döndürür', () => {
    const s = new PersonService(new PersonRepo());
    s.repo.add(new Person(1, 'Zeynep', PH1));
    s.repo.add(new Person(2, 'Ali', PH2));
    s.repo.add(new Person(3, 'Ali', PH3));
    expect(s.search('').map((p) => p.id)).toEqual([2, 3, 1]);
  });

  it('PersonService.search Latin harfli büyük/küçük harf farkını (Élif/él) yok sayar', () => {
    const s = new PersonService(new PersonRepo());
    s.register('Élif', PH1);
    s.register('Ali', PH2);
    expect(s.search('él').map((p) => p.id)).toEqual([1]);
    expect(s.search('ÉL').map((p) => p.id)).toEqual([1]);
  });

  it('PersonService.exportText PersonRepo.dump ile aynı metni döndürür', () => {
    const s = new PersonService(new PersonRepo());
    s.register('Ali', PH1);
    s.register('Ayşe', PH2);
    expect(s.exportText()).toBe(s.repo.dump());
    expect(s.exportText().length).toBeGreaterThan(0);
  });

  it('PersonService.importText depoyu metindeki kayıtlarla değiştirir', () => {
    const s = new PersonService(new PersonRepo());
    s.register('Ali', PH1);
    s.importText('2|Ayşe|' + PH2 + '\n5|Can|' + PH3);
    expect(s.repo.all().map((p) => p.id)).toEqual([2, 5]);
    expect(s.repo.get(5).name).toBe('Can');
  });

  it("PersonService.importText geçersiz metinde RangeError fırlatır ve depoyu değiştirmez", () => {
    const s = new PersonService(new PersonRepo());
    s.register('Ali', PH1);
    const before = s.repo.dump();
    expect(() => s.importText('1|Veli|' + PH2 + '\nx|Bad|' + PH3)).toThrow(RangeError);
    expect(s.repo.dump()).toBe(before);
  });

  it('PersonService.search telefon ön ekiyle eşleşen kişiyi döndürür', () => {
    const s = new PersonService(new PersonRepo());
    s.register('Ali', PH1);
    s.register('Zeynep', PH2);
    expect(s.search('+905550000002').map((p) => p.id)).toEqual([2]);
    expect(s.search('+9055500').map((p) => p.id)).toEqual([1, 2]);
  });

  it('PersonService.search telefon önekini harfi harfine karşılaştırır; "905" ile "+905..." telefonu eşleşmez', () => {
    const s = new PersonService(new PersonRepo());
    s.register('Ali', PH1);
    expect(s.search('905')).toEqual([]);
    expect(s.search('+90555').map((p) => p.id)).toEqual([1]);
  });

  it('PersonService.search hem adı hem telefonu eşleşen kişiyi sonuçta bir kez döndürür', () => {
    const s = new PersonService(new PersonRepo());
    s.register('+905', PH1);
    const result = s.search('+905');
    expect(result.map((p) => p.id)).toEqual([1]);
  });

  it("PersonService.search ad veya telefonla eşleşen kişileri ada, eşitlikte id'ye göre sıralar", () => {
    const s = new PersonService(new PersonRepo());
    s.repo.add(new Person(1, 'Zeki', PH1));
    s.repo.add(new Person(2, 'Ali', PH2));
    s.repo.add(new Person(3, 'Ali', PH3));
    expect(s.search('+9055500').map((p) => p.id)).toEqual([2, 3, 1]);
  });

  it('PersonService.remove id\'li kişiyi siler; sonra repo.get NotFoundError fırlatır', () => {
    const s = new PersonService(new PersonRepo());
    const p = s.register('Ali', PH1);
    s.remove(p.id);
    expect(() => s.repo.get(p.id)).toThrow(NotFoundError);
  });

  it('PersonService.remove silinen kişiyi arama sonuçlarından çıkarır', () => {
    const s = new PersonService(new PersonRepo());
    const p = s.register('Ali', PH1);
    s.register('Veli', PH2);
    s.remove(p.id);
    expect(s.search('').map((x) => x.id)).toEqual([2]);
  });

  it('PersonService.remove olmayan id için NotFoundError fırlatır', () => {
    const s = new PersonService(new PersonRepo());
    s.register('Ali', PH1);
    expect(() => s.remove(42)).toThrow(NotFoundError);
  });

  it('PersonService.remove yalnız verilen id\'li kişiyi siler, diğer kişiler kalır', () => {
    const s = new PersonService(new PersonRepo());
    s.register('Ali', PH1);
    s.register('Veli', PH2);
    s.register('Can', PH3);
    s.remove(2);
    expect(s.repo.all().map((p) => p.id)).toEqual([1, 3]);
  });
});
