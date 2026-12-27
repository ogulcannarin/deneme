import { describe, it, expect } from 'vitest';
import { Spend } from './spend_record';
import { NotFoundError, SpendRepo } from './spend_repo';
import { SpendService } from './spend_service';

const NL = String.fromCharCode(10);
const CR = String.fromCharCode(13);
const HDR = 'id,day,category,cents,note';

function lines(...rows: string[]): string {
  return rows.join(NL);
}

function service(rows: Array<[number, string, string, number]>): SpendService {
  const repo = new SpendRepo();
  for (const [id, day, cat, cents] of rows) {
    repo.add(new Spend(id, day, cat, cents));
  }
  return new SpendService(repo);
}

describe('Spend', () => {
  it('kurucu id, day, category ve cents alanlarını aynı adlarla saklar', () => {
    const s = new Spend(3, '2024-05-17', 'food', 1250);
    expect(s.id).toBe(3);
    expect(s.day).toBe('2024-05-17');
    expect(s.category).toBe('food');
    expect(s.cents).toBe(1250);
  });

  it('id 1 kabul edilir; id 0 ve 1.5 RangeError fırlatır', () => {
    expect(() => new Spend(1, '2024-01-01', 'food', 1)).not.toThrow();
    expect(() => new Spend(0, '2024-01-01', 'food', 1)).toThrow(RangeError);
    expect(() => new Spend(1.5, '2024-01-01', 'food', 1)).toThrow(RangeError);
  });

  it('day YYYY-AA-GG biçimindeki geçerli tarihleri kabul eder (ay 01-12, gün 01-31, takvim denetimi yok)', () => {
    expect(() => new Spend(1, '2024-01-01', 'food', 1)).not.toThrow();
    expect(() => new Spend(1, '2024-12-31', 'food', 1)).not.toThrow();
    expect(() => new Spend(1, '2024-02-30', 'food', 1)).not.toThrow();
  });

  it('day ayı 00 veya 13, günü 00 veya 32 ya da biçimi YYYY-AA-GG dışındaysa RangeError fırlatır', () => {
    expect(() => new Spend(1, '2024-00-10', 'food', 1)).toThrow(RangeError);
    expect(() => new Spend(1, '2024-13-10', 'food', 1)).toThrow(RangeError);
    expect(() => new Spend(1, '2024-01-00', 'food', 1)).toThrow(RangeError);
    expect(() => new Spend(1, '2024-01-32', 'food', 1)).toThrow(RangeError);
    expect(() => new Spend(1, '2024-1-05', 'food', 1)).toThrow(RangeError);
    expect(() => new Spend(1, '2024/01/05', 'food', 1)).toThrow(RangeError);
  });

  it('day yılı dört haneli değilse RangeError fırlatır', () => {
    expect(() => new Spend(1, '24-01-05', 'food', 1)).toThrow(RangeError);
    expect(() => new Spend(1, '202-01-05', 'food', 1)).toThrow(RangeError);
  });

  it('category yalnız küçük a-z harflerinden oluşan boş olmayan metinleri kabul eder', () => {
    expect(() => new Spend(1, '2024-01-01', 'a', 1)).not.toThrow();
    expect(() => new Spend(1, '2024-01-01', 'food', 1)).not.toThrow();
  });

  it('category boşsa veya a-z dışında karakter içeriyorsa RangeError fırlatır', () => {
    expect(() => new Spend(1, '2024-01-01', '', 1)).toThrow(RangeError);
    expect(() => new Spend(1, '2024-01-01', 'Food', 1)).toThrow(RangeError);
    expect(() => new Spend(1, '2024-01-01', 'food1', 1)).toThrow(RangeError);
    expect(() => new Spend(1, '2024-01-01', 'food drink', 1)).toThrow(RangeError);
    expect(() => new Spend(1, '2024-01-01', 'çay', 1)).toThrow(RangeError);
  });

  it('cents 1 kabul edilir; 0, -5 ve 2.5 RangeError fırlatır', () => {
    expect(() => new Spend(1, '2024-01-01', 'food', 1)).not.toThrow();
    expect(() => new Spend(1, '2024-01-01', 'food', 0)).toThrow(RangeError);
    expect(() => new Spend(1, '2024-01-01', 'food', -5)).toThrow(RangeError);
    expect(() => new Spend(1, '2024-01-01', 'food', 2.5)).toThrow(RangeError);
  });

  it('NotFoundError, Error sınıfından türetilmiş dışa aktarılmış bir sınıftır', () => {
    expect(new NotFoundError('x')).toBeInstanceOf(Error);
    expect(new NotFoundError('x')).toBeInstanceOf(NotFoundError);
  });

  it('note verilmezse beşinci argüman varsayılan olarak boş metin olur', () => {
    expect(new Spend(1, '2024-01-01', 'food', 1).note).toBe('');
  });

  it('kurucu note argümanını salt okunur note alanında aynen saklar', () => {
    expect(new Spend(1, '2024-01-01', 'food', 1, 'öğle yemeği').note).toBe('öğle yemeği');
  });

  it('note virgül içerirse RangeError fırlatır', () => {
    expect(() => new Spend(1, '2024-01-01', 'food', 1, 'a,b')).toThrow(RangeError);
  });

  it('note satır sonu LF içerirse RangeError fırlatır', () => {
    expect(() => new Spend(1, '2024-01-01', 'food', 1, 'a' + NL + 'b')).toThrow(RangeError);
  });

  it('note satır sonu CR içerirse RangeError fırlatır', () => {
    expect(() => new Spend(1, '2024-01-01', 'food', 1, 'a' + CR + 'b')).toThrow(RangeError);
  });

  it('note virgül ve satır sonu içermeyen metinleri, boş metin dahil, kabul eder', () => {
    expect(() => new Spend(1, '2024-01-01', 'food', 1, '')).not.toThrow();
    expect(() => new Spend(1, '2024-01-01', 'food', 1, 'bir not')).not.toThrow();
  });
});

describe('SpendRepo', () => {
  it('add aynı id ile ikinci bir kaydı RangeError ile reddeder', () => {
    const repo = new SpendRepo();
    repo.add(new Spend(1, '2024-01-01', 'food', 100));
    expect(() => repo.add(new Spend(1, '2024-02-02', 'rent', 200))).toThrow(RangeError);
  });

  it('add farklı id li kayıtları saklar ve all bunları döndürür', () => {
    const repo = new SpendRepo();
    repo.add(new Spend(1, '2024-01-01', 'food', 100));
    repo.add(new Spend(2, '2024-01-02', 'rent', 200));
    expect(repo.all().map((s) => s.id).sort()).toEqual([1, 2]);
  });

  it('remove olmayan id için NotFoundError fırlatır', () => {
    const repo = new SpendRepo();
    expect(() => repo.remove(7)).toThrow(NotFoundError);
  });

  it('remove var olan kaydı siler; all sonrasında onu içermez', () => {
    const repo = new SpendRepo();
    repo.add(new Spend(1, '2024-01-01', 'food', 100));
    repo.add(new Spend(2, '2024-01-02', 'rent', 200));
    repo.remove(1);
    expect(repo.all().map((s) => s.id)).toEqual([2]);
  });

  it('all kayıtları day sırasına göre, eşitlikte id artan sırada döndürür', () => {
    const repo = new SpendRepo();
    repo.add(new Spend(2, '2024-03-01', 'food', 100));
    repo.add(new Spend(1, '2024-03-01', 'rent', 200));
    repo.add(new Spend(3, '2024-01-05', 'fun', 300));
    expect(repo.all().map((s) => s.id)).toEqual([3, 1, 2]);
  });

  it('toCsv ilk satırı tam olarak id,day,category,cents,note yapar, kayıtları id sırasıyla NL ile birleştirir ve sonda satır sonu koymaz', () => {
    const repo = new SpendRepo();
    repo.add(new Spend(2, '2024-01-02', 'food', 500));
    repo.add(new Spend(1, '2024-05-01', 'rent', 90000));
    expect(repo.toCsv()).toBe(lines(HDR, '1,2024-05-01,rent,90000,', '2,2024-01-02,food,500,'));
  });

  it('boş depo için toCsv yalnızca başlık satırını döndürür', () => {
    expect(new SpendRepo().toCsv()).toBe(HDR);
  });

  it('toCsv her veri satırını id,day,category,cents,note biçiminde yazar ve boş notun son alanı boş kalır', () => {
    const repo = new SpendRepo();
    repo.add(new Spend(4, '2024-02-10', 'fun', 700));
    expect(repo.toCsv()).toBe(lines(HDR, '4,2024-02-10,fun,700,'));
  });

  it('toCsv dolu notu satırın beşinci ve son alanı olarak yazar', () => {
    const repo = new SpendRepo();
    repo.add(new Spend(1, '2024-05-01', 'rent', 90000, 'kira'));
    expect(repo.toCsv()).toBe(lines(HDR, '1,2024-05-01,rent,90000,kira'));
  });

  it('fromCsv toCsv çıktısını aynı kayıtlara geri okur', () => {
    const repo = new SpendRepo();
    repo.add(new Spend(2, '2024-01-02', 'food', 500));
    repo.add(new Spend(1, '2024-05-01', 'rent', 90000));
    const csv = repo.toCsv();
    const back = SpendRepo.fromCsv(csv);
    expect(back.all().length).toBe(2);
    expect(back.toCsv()).toBe(csv);
  });

  it('toCsv sonra fromCsv, notlarıyla birlikte aynı kayıtları geri okur', () => {
    const repo = new SpendRepo();
    repo.add(new Spend(2, '2024-01-02', 'food', 500, 'öğle yemeği'));
    repo.add(new Spend(1, '2024-05-01', 'rent', 90000, ''));
    const csv = repo.toCsv();
    const back = SpendRepo.fromCsv(csv);
    expect(back.toCsv()).toBe(csv);
    expect(back.all().find((s) => s.id === 2)?.note).toBe('öğle yemeği');
    expect(back.all().find((s) => s.id === 1)?.note).toBe('');
  });

  it('fromCsv beşinci alanı note olarak okur', () => {
    const repo = SpendRepo.fromCsv(lines(HDR, '1,2024-01-01,food,500,kahve'));
    expect(repo.all()[0].note).toBe('kahve');
  });

  it('fromCsv boş not alanını note için boş metin yapar', () => {
    const repo = SpendRepo.fromCsv(lines(HDR, '1,2024-01-01,food,500,'));
    expect(repo.all()[0].note).toBe('');
  });

  it('fromCsv eski 4 sütunlu başlığı id,day,category,cents RangeError ile reddeder', () => {
    expect(() => SpendRepo.fromCsv(lines('id,day,category,cents', '1,2024-01-01,food,500'))).toThrow(RangeError);
  });

  it('fromCsv başlık tam olarak id,day,category,cents değilse RangeError fırlatır', () => {
    expect(() => SpendRepo.fromCsv('')).toThrow(RangeError);
    expect(() => SpendRepo.fromCsv(lines('ID,day,category,cents'))).toThrow(RangeError);
    expect(() => SpendRepo.fromCsv(lines('id,day,category'))).toThrow(RangeError);
  });

  it('fromCsv tam olarak id,day,category,cents,note başlığını kabul eder ve yalnız başlık içeren metinden boş depo döndürür', () => {
    expect(SpendRepo.fromCsv(HDR).all().length).toBe(0);
  });

  it('fromCsv veri satırında tam 5 alan yoksa RangeError fırlatır', () => {
    expect(() => SpendRepo.fromCsv(lines(HDR, '1,2024-01-01,food'))).toThrow(RangeError);
    expect(() => SpendRepo.fromCsv(lines(HDR, '1,2024-01-01,food,500'))).toThrow(RangeError);
    expect(() => SpendRepo.fromCsv(lines(HDR, '1,2024-01-01,food,500,a,b'))).toThrow(RangeError);
  });

  it('fromCsv id veya cents tam sayı değilse RangeError fırlatır', () => {
    expect(() => SpendRepo.fromCsv(lines(HDR, '1.5,2024-01-01,food,500,'))).toThrow(RangeError);
    expect(() => SpendRepo.fromCsv(lines(HDR, 'abc,2024-01-01,food,500,'))).toThrow(RangeError);
    expect(() => SpendRepo.fromCsv(lines(HDR, '1,2024-01-01,food,2.5,'))).toThrow(RangeError);
    expect(() => SpendRepo.fromCsv(lines(HDR, '1,2024-01-01,food,x,'))).toThrow(RangeError);
  });

  it('fromCsv geçersiz bir kaydı (kötü gün, kötü kategori, id 0, cents 0) RangeError ile reddeder', () => {
    expect(() => SpendRepo.fromCsv(lines(HDR, '1,2024-13-01,food,500,'))).toThrow(RangeError);
    expect(() => SpendRepo.fromCsv(lines(HDR, '1,2024-01-01,Food,500,'))).toThrow(RangeError);
    expect(() => SpendRepo.fromCsv(lines(HDR, '0,2024-01-01,food,500,'))).toThrow(RangeError);
    expect(() => SpendRepo.fromCsv(lines(HDR, '1,2024-01-01,food,0,'))).toThrow(RangeError);
  });

  it('fromCsv aynı id iki kez geçerse RangeError fırlatır', () => {
    expect(() =>
      SpendRepo.fromCsv(lines(HDR, '1,2024-01-01,food,500,', '1,2024-01-02,rent,700,')),
    ).toThrow(RangeError);
  });
});

describe('SpendService', () => {
  it('SpendService kurucusu verilen depoyu herkese açık repo alanında tutar', () => {
    const repo = new SpendRepo();
    const svc = new SpendService(repo);
    expect(svc.repo).toBe(repo);
  });

  it('record boş depoda id 1 olan kaydı oluşturup depoya ekler ve döndürür', () => {
    const svc = new SpendService(new SpendRepo());
    const s = svc.record('2024-05-01', 'food', 100);
    expect(s.id).toBe(1);
    expect(s.day).toBe('2024-05-01');
    expect(s.category).toBe('food');
    expect(s.cents).toBe(100);
    expect(svc.repo.all().length).toBe(1);
  });

  it('record yeni id yi mevcut en büyük id + 1 yapar', () => {
    const repo = new SpendRepo();
    repo.add(new Spend(5, '2024-01-01', 'food', 100));
    const svc = new SpendService(repo);
    expect(svc.record('2024-05-01', 'food', 100).id).toBe(6);
    expect(svc.record('2024-05-02', 'food', 100).id).toBe(7);
  });

  it('record note verilmezse not alanını boş metin yapar', () => {
    const svc = new SpendService(new SpendRepo());
    expect(svc.record('2024-05-01', 'food', 100).note).toBe('');
  });

  it('record dördüncü argüman note yu yeni kayda geçirir ve depoya o notla ekler', () => {
    const svc = new SpendService(new SpendRepo());
    const s = svc.record('2024-05-01', 'food', 100, 'kahve');
    expect(s.note).toBe('kahve');
    expect(svc.repo.all()[0].note).toBe('kahve');
  });

  it('record virgül içeren note için RangeError fırlatır ve depoya kayıt eklemez', () => {
    const svc = new SpendService(new SpendRepo());
    expect(() => svc.record('2024-05-01', 'food', 100, 'a,b')).toThrow(RangeError);
    expect(svc.repo.all().length).toBe(0);
  });

  it('monthTotal ay içindeki kayıtların cents toplamını, ay boşsa 0 döndürür', () => {
    const svc = service([
      [1, '2024-05-01', 'food', 100],
      [2, '2024-05-31', 'rent', 250],
      [3, '2024-06-01', 'food', 900],
      [4, '2023-05-10', 'food', 40],
    ]);
    expect(svc.monthTotal('2024-05')).toBe(350);
    expect(svc.monthTotal('2024-07')).toBe(0);
  });

  it('monthTotal ay biçimi YYYY-AA dışındaysa RangeError fırlatır', () => {
    const svc = service([[1, '2024-05-01', 'food', 100]]);
    expect(() => svc.monthTotal('2024-5')).toThrow(RangeError);
    expect(() => svc.monthTotal('24-05')).toThrow(RangeError);
    expect(() => svc.monthTotal('2024-05-01')).toThrow(RangeError);
    expect(() => svc.monthTotal('2024/05')).toThrow(RangeError);
  });

  it('monthTotal ay kısmı 01-12 dışındaysa RangeError fırlatır; 01 ve 12 kabul edilir', () => {
    const svc = service([[1, '2024-05-01', 'food', 100]]);
    expect(svc.monthTotal('2024-01')).toBe(0);
    expect(svc.monthTotal('2024-12')).toBe(0);
    expect(() => svc.monthTotal('2024-00')).toThrow(RangeError);
    expect(() => svc.monthTotal('2024-13')).toThrow(RangeError);
  });

  it('byCategory ay kategori toplamlarını döndürür; o ayda harcaması olmayan kategori yer almaz', () => {
    const svc = service([
      [1, '2024-05-01', 'food', 100],
      [2, '2024-05-09', 'food', 50],
      [3, '2024-05-20', 'rent', 900],
      [4, '2024-06-01', 'fun', 7],
    ]);
    expect(svc.byCategory('2024-05')).toEqual({ food: 150, rent: 900 });
  });

  it('byCategory o ayda hiç harcama yoksa boş nesne döndürür', () => {
    const svc = service([[1, '2024-05-01', 'food', 100]]);
    expect(svc.byCategory('2024-07')).toEqual({});
  });

  it('byCategory ay biçimi geçersizse (ör. 2024-13, 2024-1) RangeError fırlatır', () => {
    const svc = service([[1, '2024-05-01', 'food', 100]]);
    expect(() => svc.byCategory('2024-13')).toThrow(RangeError);
    expect(() => svc.byCategory('2024-1')).toThrow(RangeError);
  });

  it('largest n harcamayı cents azalan, eşitlikte id artan sırada döndürür', () => {
    const svc = service([
      [1, '2024-05-01', 'food', 300],
      [2, '2024-05-02', 'rent', 500],
      [3, '2024-05-03', 'food', 500],
      [4, '2024-05-04', 'fun', 100],
    ]);
    expect(svc.largest(2).map((s) => s.id)).toEqual([2, 3]);
    expect(svc.largest(3).map((s) => s.id)).toEqual([2, 3, 1]);
  });

  it('largest n 0 için boş dizi döndürür; n 0 dan küçükse RangeError fırlatır', () => {
    const svc = service([[1, '2024-05-01', 'food', 300]]);
    expect(svc.largest(0)).toEqual([]);
    expect(() => svc.largest(-1)).toThrow(RangeError);
  });
});

describe('SpendService bütçe', () => {
  it('setBudget ile konan aylık bütçeyi aşan kategori overBudget ile, aşım tutarıyla (harcama eksi bütçe) listelenir', () => {
    const svc = service([[1, '2025-06-10', 'food', 7000]]);
    svc.setBudget('food', 5000);
    expect(svc.overBudget('2025-06')).toEqual([
      { category: 'food', spentCents: 7000, budgetCents: 5000, overCents: 2000 },
    ]);
  });

  it('harcama bütçeyi bir kuruş aşarsa kategori listelenir ve overCents 1 olur', () => {
    const svc = service([[1, '2025-06-10', 'food', 5001]]);
    svc.setBudget('food', 5000);
    expect(svc.overBudget('2025-06')).toEqual([
      { category: 'food', spentCents: 5001, budgetCents: 5000, overCents: 1 },
    ]);
  });

  it('harcama bütçeye tam eşitse kategori overBudget listesinde yer almaz', () => {
    const svc = service([[1, '2025-06-10', 'food', 5000]]);
    svc.setBudget('food', 5000);
    expect(svc.overBudget('2025-06')).toEqual([]);
  });

  it('harcama bütçenin altındaysa kategori overBudget listesinde yer almaz', () => {
    const svc = service([[1, '2025-06-10', 'food', 4999]]);
    svc.setBudget('food', 5000);
    expect(svc.overBudget('2025-06')).toEqual([]);
  });

  it('bütçe konulmadan önceki aylar da dahil her aya uygulanır: 2025-03 harcaması 7000, bütçe 5000 ise 2025-03 için food 2000 aşar', () => {
    const svc = service([[1, '2025-03-10', 'food', 7000]]);
    svc.setBudget('food', 5000);
    expect(svc.overBudget('2025-03')).toEqual([
      { category: 'food', spentCents: 7000, budgetCents: 5000, overCents: 2000 },
    ]);
  });

  it('bütçe bir kez konduktan sonra sonraki herhangi bir ayda da aynı aylık tutarla uygulanır', () => {
    const svc = service([
      [1, '2025-07-03', 'food', 6000],
      [2, '2025-08-03', 'food', 5500],
    ]);
    svc.setBudget('food', 5000);
    expect(svc.overBudget('2025-07')).toEqual([
      { category: 'food', spentCents: 6000, budgetCents: 5000, overCents: 1000 },
    ]);
    expect(svc.overBudget('2025-08')).toEqual([
      { category: 'food', spentCents: 5500, budgetCents: 5000, overCents: 500 },
    ]);
  });

  it('bütçe konduktan sonra o aya yapılan yeni bir harcama da overBudget a yansır', () => {
    const svc = service([]);
    svc.setBudget('food', 5000);
    svc.record('2025-06-15', 'food', 6000);
    expect(svc.overBudget('2025-06')).toEqual([
      { category: 'food', spentCents: 6000, budgetCents: 5000, overCents: 1000 },
    ]);
  });

  it('setBudget ikinci kez çağrılırsa yalnızca son verilen tutar geçerli olur', () => {
    const svc = service([[1, '2025-06-10', 'food', 7000]]);
    svc.setBudget('food', 5000);
    svc.setBudget('food', 9000);
    expect(svc.overBudget('2025-06')).toEqual([]);
  });

  it('o ayda harcaması olmayan bütçeli kategori overBudget listesinde yer almaz', () => {
    const svc = service([[1, '2025-06-10', 'rent', 100]]);
    svc.setBudget('food', 5000);
    expect(svc.overBudget('2025-06')).toEqual([]);
  });

  it('birden fazla aşan kategori kategori adına göre artan sırada, her biri kendi bütçesine göre listelenir; aşmayan kategori listelenmez', () => {
    const svc = service([
      [1, '2025-06-10', 'food', 7000],
      [2, '2025-06-11', 'rent', 3000],
      [3, '2025-06-12', 'fun', 900],
      [4, '2025-06-13', 'bills', 1200],
    ]);
    svc.setBudget('food', 5000);
    svc.setBudget('rent', 2500);
    svc.setBudget('fun', 1000);
    svc.setBudget('bills', 1200);
    expect(svc.overBudget('2025-06')).toEqual([
      { category: 'food', spentCents: 7000, budgetCents: 5000, overCents: 2000 },
      { category: 'rent', spentCents: 3000, budgetCents: 2500, overCents: 500 },
    ]);
  });

  it('overBudget yalnızca istenen ayın harcamasına bakar; başka aydaki harcama sayılmaz', () => {
    const svc = service([
      [1, '2025-06-10', 'food', 3000],
      [2, '2025-07-10', 'food', 9000],
    ]);
    svc.setBudget('food', 5000);
    expect(svc.overBudget('2025-06')).toEqual([]);
    expect(svc.overBudget('2025-07')).toEqual([
      { category: 'food', spentCents: 9000, budgetCents: 5000, overCents: 4000 },
    ]);
  });

  it('hiç bütçe konulmamışsa overBudget boş dizi döndürür', () => {
    const svc = service([[1, '2025-06-10', 'food', 7000]]);
    expect(svc.overBudget('2025-06')).toEqual([]);
  });

  it('overBudget ay biçimi geçersizse (2025-13, 2025-6, 2025-00) RangeError fırlatır', () => {
    const svc = service([[1, '2025-06-10', 'food', 7000]]);
    svc.setBudget('food', 5000);
    expect(() => svc.overBudget('2025-13')).toThrow(RangeError);
    expect(() => svc.overBudget('2025-6')).toThrow(RangeError);
    expect(() => svc.overBudget('2025-00')).toThrow(RangeError);
  });

  it('overBudget geçerli 2025-12 ayı için hata vermeden sonuç döndürür', () => {
    const svc = service([[1, '2025-12-10', 'food', 7000]]);
    svc.setBudget('food', 5000);
    expect(svc.overBudget('2025-12')).toEqual([
      { category: 'food', spentCents: 7000, budgetCents: 5000, overCents: 2000 },
    ]);
  });

  it('bütçeler yalnızca bellekte tutulur: fromCsv ile geri okunan depoyla kurulan yeni SpendService bütçeleri taşımaz', () => {
    const svc = service([[1, '2025-06-10', 'food', 7000]]);
    svc.setBudget('food', 5000);
    expect(svc.overBudget('2025-06').length).toBe(1);
    const restored = new SpendService(SpendRepo.fromCsv(svc.repo.toCsv()));
    expect(restored.overBudget('2025-06')).toEqual([]);
  });

  it('toCsv bütçeleri yazmaz: bütçe konulmuş servisin depo CSV çıktısı bütçe konulmadan öncekiyle aynıdır', () => {
    const svc = service([[1, '2025-06-10', 'food', 7000]]);
    const before = svc.repo.toCsv();
    svc.setBudget('food', 5000);
    expect(svc.repo.toCsv()).toBe(before);
  });
});
