import { describe, it, expect } from 'vitest';
import { emptyData, serialize, deserialize } from './storage';
import { Registry } from './children_parents';
import { Attendance } from './attendance';
import { menuAllergyCheck } from './allergies_menu';
import { Billing } from './billing';
import { runProgram } from "./program_runner";

function setup() {
  const d = emptyData();
  const r = new Registry(d);
  const cid = r.addChild('Ali');
  const pid = r.addParent(cid, 'Ayşe');
  return { d, r, cid, pid, b: new Billing(d) };
}

describe('veri', () => {
  it('veri serialize ve deserialize ile yazılıp okununca aynı veri çıkar', () => {
    const d = emptyData();
    new Registry(d).addChild('Ali');
    expect(deserialize(serialize(d))).toEqual(d);
  });
});

describe('çocuk ve veli kaydı', () => {
  it('addChild ilk iki çocuğa 1 ve 2 numaralarını verir', () => {
    const r = new Registry(emptyData());
    expect(r.addChild('Ali')).toBe(1);
    expect(r.addChild('Ayşe')).toBe(2);
  });
  it('addParent veliyi çocuğa ekler; listAll velisini parents listesinde gösterir', () => {
    const r = new Registry(emptyData());
    const id = r.addChild('Ali');
    r.addParent(id, 'Ayşe');
    expect(r.listAll()[0].parents).toEqual(['Ayşe']);
  });
  it('listAll her çocuğun id, adı, velileri, izinli kişileri ve alerjilerini verir', () => {
    const r = new Registry(emptyData());
    const id = r.addChild('Ali');
    r.addParent(id, 'Ayşe');
    r.addPickupPerson(id, 'Mehmet');
    r.addAllergy(id, 'süt');
    expect(r.listAll()).toEqual([{ id: 1, name: 'Ali', parents: ['Ayşe'], pickupPersons: ['Mehmet'], allergies: ['süt'] }]);
  });
  it('bir çocuğun iki velisi eklenme sırasıyla parents listesinde yer alır', () => {
    const r = new Registry(emptyData());
    const id = r.addChild('Ali');
    r.addParent(id, 'Ayşe');
    r.addParent(id, 'Veli');
    expect(r.listAll()[0].parents).toEqual(['Ayşe', 'Veli']);
  });
  it('birden çok çocuk kendi velileriyle ayrı ayrı listelenir', () => {
    const r = new Registry(emptyData());
    const a = r.addChild('Ali');
    const z = r.addChild('Zeynep');
    r.addParent(a, 'Ayşe');
    r.addParent(z, 'Can');
    expect(r.listAll()).toEqual([
      { id: 1, name: 'Ali', parents: ['Ayşe'], pickupPersons: [], allergies: [] },
      { id: 2, name: 'Zeynep', parents: ['Can'], pickupPersons: [], allergies: [] },
    ]);
  });
  it('bir çocuğa birden çok alerji kaydedilir ve hepsi allergies listesinde tutulur', () => {
    const r = new Registry(emptyData());
    const id = r.addChild('Ali');
    r.addAllergy(id, 'süt');
    r.addAllergy(id, 'yumurta');
    expect(r.listAll()[0].allergies).toEqual(['süt', 'yumurta']);
  });
});

describe('giriş ve alış', () => {
  it('arrive, arrivals listesine childId, day (YYYY-MM-DD, örn. 2026-03-15) ve time (HH:MM, örn. 08:15) olarak kayıt ekler', () => {
    const d = emptyData();
    const id = new Registry(d).addChild('Ali');
    new Attendance(d).arrive(id, '2026-03-15', '08:15');
    expect(d.arrivals).toEqual([{ childId: 1, day: '2026-03-15', time: '08:15' }]);
  });
  it('aynı çocuğun farklı günlerdeki gelişleri her biri kendi day değeriyle ayrı kayıt olarak tutulur', () => {
    const d = emptyData();
    const id = new Registry(d).addChild('Ali');
    const att = new Attendance(d);
    att.arrive(id, '2026-03-14', '08:15');
    att.arrive(id, '2026-03-15', '08:20');
    expect(d.arrivals).toEqual([
      { childId: 1, day: '2026-03-14', time: '08:15' },
      { childId: 1, day: '2026-03-15', time: '08:20' },
    ]);
  });
  it('izinli kişi pickUp ile alırsa pickups listesine childId, collector, day (YYYY-MM-DD) ve time (örn. 17:40) eklenir', () => {
    const d = emptyData();
    const r = new Registry(d);
    const id = r.addChild('Ali');
    r.addPickupPerson(id, 'Mehmet');
    new Attendance(d).pickUp(id, 'Mehmet', '2026-03-15', '17:40');
    expect(d.pickups).toEqual([{ childId: 1, collector: 'Mehmet', day: '2026-03-15', time: '17:40' }]);
  });
  it('izinli olmayan birine pickUp Error fırlatır ve pickups listesine hiçbir kayıt eklenmez', () => {
    const d = emptyData();
    const r = new Registry(d);
    const id = r.addChild('Ali');
    r.addPickupPerson(id, 'Mehmet');
    const att = new Attendance(d);
    expect(() => att.pickUp(id, 'Eve', '2026-03-15', '17:40')).toThrow(Error);
    expect(d.pickups).toEqual([]);
  });
});

describe('alerji ve menü', () => {
  it('alerji kelimesi menü yemeğinin içinde geçiyorsa eşleşir ve child, allergy, menuItem döner', () => {
    const r = new Registry(emptyData());
    const id = r.addChild('Ali');
    r.addAllergy(id, 'süt');
    expect(menuAllergyCheck(r, ['süt çorbası', 'pilav'])).toEqual([
      { childId: 1, childName: 'Ali', allergy: 'süt', menuItem: 'süt çorbası' },
    ]);
  });
  it('eşleşme büyük küçük harf farkını yok sayar: alerji Süt, menü süt çorbası ile eşleşir', () => {
    const r = new Registry(emptyData());
    const id = r.addChild('Ali');
    r.addAllergy(id, 'Süt');
    const res = menuAllergyCheck(r, ['süt çorbası']);
    expect(res).toHaveLength(1);
    expect(res[0].menuItem).toBe('süt çorbası');
  });
  it('Türkçe İ harfi için de büyük küçük harf farkı yok sayılır: alerji İncir, menü incir reçeli ile eşleşir', () => {
    const r = new Registry(emptyData());
    const id = r.addChild('Ali');
    r.addAllergy(id, 'İncir');
    const res = menuAllergyCheck(r, ['incir reçeli']);
    expect(res).toHaveLength(1);
    expect(res[0].menuItem).toBe('incir reçeli');
  });
  it('alerji hiçbir menü yemeğinin adında geçmiyorsa sonuç boş dizi olur', () => {
    const r = new Registry(emptyData());
    const id = r.addChild('Ali');
    r.addAllergy(id, 'fıstık');
    expect(menuAllergyCheck(r, ['pilav', 'mercimek çorbası'])).toEqual([]);
  });
  it('bir çocuğun iki alerjisi ve menüde iki eşleşen yemek varsa her eşleşme için ayrı sonuç döner', () => {
    const r = new Registry(emptyData());
    const id = r.addChild('Ali');
    r.addAllergy(id, 'süt');
    r.addAllergy(id, 'yumurta');
    const res = menuAllergyCheck(r, ['süt çorbası', 'yumurtalı omlet']);
    expect(res).toHaveLength(2);
    expect(res).toContainEqual({ childId: 1, childName: 'Ali', allergy: 'süt', menuItem: 'süt çorbası' });
    expect(res).toContainEqual({ childId: 1, childName: 'Ali', allergy: 'yumurta', menuItem: 'yumurtalı omlet' });
  });
  it('alerjisi olmayan çocuk hiçbir eşleşmede görünmez', () => {
    const r = new Registry(emptyData());
    const a = r.addChild('Ali');
    r.addChild('Zeynep');
    r.addAllergy(a, 'süt');
    const res = menuAllergyCheck(r, ['süt']);
    expect(res).toHaveLength(1);
    expect(res[0].childName).toBe('Ali');
  });
});

describe('faturalama', () => {
  it('bill aylık ücreti bir kez ekler; aynı ay tekrar faturalanınca borç değişmez', () => {
    const { cid, pid, b } = setup();
    b.setMonthlyFee(cid, 1500);
    b.bill('2026-03');
    expect(b.debt(pid)).toBe(1500);
    b.bill('2026-03');
    expect(b.debt(pid)).toBe(1500);
  });
  it('farklı bir ay faturalanınca aylık ücret tekrar eklenir', () => {
    const { cid, pid, b } = setup();
    b.setMonthlyFee(cid, 1500);
    b.bill('2026-03');
    b.bill('2026-04');
    expect(b.debt(pid)).toBe(3000);
  });
  it('aylık ücreti olmayan çocuk faturalanınca borç oluşmaz', () => {
    const { pid, b } = setup();
    b.bill('2026-03');
    expect(b.debt(pid)).toBe(0);
  });
  it('iki velinin borcu tektir: bir velinin ödemesi diğer velinin gördüğü borcu da azaltır', () => {
    const { r, cid, pid, b } = setup();
    const p2 = r.addParent(cid, 'Veli');
    b.setMonthlyFee(cid, 1500);
    b.bill('2026-03');
    b.pay(pid, 500);
    expect(b.debt(p2)).toBe(1000);
    expect(b.debt(pid)).toBe(1000);
  });
  it('geç alma ücreti, kapanıştan sonraki dakika sayısı çarpı dakika ücretidir ve borca eklenir', () => {
    const { cid, pid, b } = setup();
    b.setLateFee(10, '18:00');
    expect(b.recordLateFee(cid, '18:20')).toBe(200);
    expect(b.debt(pid)).toBe(200);
  });
  it('kapanış saatinde (18:00) alınan çocuk için geç alma ücreti 0 olur', () => {
    const { cid, b } = setup();
    b.setLateFee(10, '18:00');
    expect(b.recordLateFee(cid, '18:00')).toBe(0);
  });
  it('kapanış saatinden bir dakika sonra (18:01) alınan çocuk için 1 dakika ücreti alınır', () => {
    const { cid, b } = setup();
    b.setLateFee(10, '18:00');
    expect(b.recordLateFee(cid, '18:01')).toBe(10);
  });
  it('kapanış saatinden önce (17:30) alınan çocuk için geç alma ücreti 0 olur', () => {
    const { cid, b } = setup();
    b.setLateFee(10, '18:00');
    expect(b.recordLateFee(cid, '17:30')).toBe(0);
  });
  it('ödeme borçtan büyükse fark kredi olarak kalır ve borç negatif görünür (1500 borç, 2000 ödeme, debt -500)', () => {
    const { cid, pid, b } = setup();
    b.setMonthlyFee(cid, 1500);
    b.bill('2026-03');
    b.pay(pid, 2000);
    expect(b.debt(pid)).toBe(-500);
  });
  it('ödeme borca tam eşitse borç 0 olur', () => {
    const { cid, pid, b } = setup();
    b.setMonthlyFee(cid, 1500);
    b.bill('2026-03');
    b.pay(pid, 1500);
    expect(b.debt(pid)).toBe(0);
  });
  it('kredi bir sonraki aylık ücretten düşülür: -500 kredi, 2026-04 faturası sonrası debt 1000', () => {
    const { cid, pid, b } = setup();
    b.setMonthlyFee(cid, 1500);
    b.bill('2026-03');
    b.pay(pid, 2000);
    b.bill('2026-04');
    expect(b.debt(pid)).toBe(1000);
  });
  it('kredi bir sonraki geç alma ücretinden düşülür: -500 kredi, 200 geç alma ücreti sonrası debt -300', () => {
    const { cid, pid, b } = setup();
    b.setMonthlyFee(cid, 1500);
    b.bill('2026-03');
    b.pay(pid, 2000);
    b.setLateFee(10, '18:00');
    expect(b.recordLateFee(cid, '18:20')).toBe(200);
    expect(b.debt(pid)).toBe(-300);
  });
  it('kısmi ödeme borcu ödenen tutar kadar azaltır (1500 borç, 500 ödeme, debt 1000)', () => {
    const { cid, pid, b } = setup();
    b.setMonthlyFee(cid, 1500);
    b.bill('2026-03');
    b.pay(pid, 500);
    expect(b.debt(pid)).toBe(1000);
  });
});

describe('program', () => {
  it('çok kelimeli çocuk adı --data verilmeden eklenir ve program yeniden başlatılınca show ile görünür', () => {
    runProgram("daycare_tracker.ts", {"args": ["add-child", "Ali Yılmaz"]});
    runProgram("daycare_tracker.ts", {"args": ["show"], "shows": ["Ali Yılmaz"]});
  });
  it('veli, izinli kişi ve alerji yeniden başlatmadan sonra show ile görünür: Ayşe Demir, Mehmet Kaya, süt', () => {
    runProgram("daycare_tracker.ts", {"args": ["add-child", "Ali"]});
    runProgram("daycare_tracker.ts", {"args": ["add-parent", "1", "Ayşe Demir"]});
    runProgram("daycare_tracker.ts", {"args": ["add-pickup", "1", "Mehmet Kaya"]});
    runProgram("daycare_tracker.ts", {"args": ["allergy", "1", "süt"]});
    runProgram("daycare_tracker.ts", {"args": ["show"], "shows": ["Ayşe Demir", "Mehmet Kaya", "süt"]});
  });
  it('tarih yazılmadan verilen geliş, yeniden başlatmadan sonra show içinde Geliş: Ali <bugünün tarihi> 08:15 olarak görünür', () => {
    runProgram("daycare_tracker.ts", {"args": ["add-child", "Ali"]});
    runProgram("daycare_tracker.ts", {"args": ["arrive", "1", "08:15"]});
    runProgram("daycare_tracker.ts", {"args": ["show"], "shows": ["Geliş: Ali {today} 08:15"]});
  });
  it('tarih yazılmadan verilen izinli alış show içinde Alış: Ali, Mehmet Kaya tarafından <bugünün tarihi> 17:40 olarak görünür ve by yazmaz', () => {
    runProgram("daycare_tracker.ts", {"args": ["add-child", "Ali"]});
    runProgram("daycare_tracker.ts", {"args": ["add-pickup", "1", "Mehmet Kaya"]});
    runProgram("daycare_tracker.ts", {"args": ["pickup", "1", "Mehmet Kaya", "17:40"]});
    runProgram("daycare_tracker.ts", {"args": ["show"], "shows": ["Alış: Ali, Mehmet Kaya tarafından {today} 17:40"], "hides": ["Ali by Mehmet Kaya"]});
  });
  it('izinli olmayan Eve için pickup çıkış kodu 2 ile reddedilir; show Alış: Ali, Eve satırını göstermez ve Geliş: Ali <bugünün tarihi> 08:15 satırını gösterir', () => {
    runProgram("daycare_tracker.ts", {"args": ["add-child", "Ali"]});
    runProgram("daycare_tracker.ts", {"args": ["add-pickup", "1", "Mehmet"]});
    runProgram("daycare_tracker.ts", {"args": ["arrive", "1", "08:15"]});
    runProgram("daycare_tracker.ts", {"args": ["pickup", "1", "Eve", "17:40"], "exit_code": 2});
    runProgram("daycare_tracker.ts", {"args": ["show"], "shows": ["Geliş: Ali {today} 08:15"], "hides": ["Alış: Ali, Eve"]});
  });
  it('menu komutu alerjisi olan çocuğu ve eşleşen yemeği gösterir, eşleşmeyen pilav yemeğini göstermez', () => {
    runProgram("daycare_tracker.ts", {"args": ["add-child", "Ali"]});
    runProgram("daycare_tracker.ts", {"args": ["allergy", "1", "Süt"]});
    runProgram("daycare_tracker.ts", {"args": ["menu", "süt çorbası,pilav"], "shows": ["Ali", "süt çorbası"], "hides": ["pilav"]});
  });
  it('aylık ücret faturalanınca debt komutu 1 numaralı velinin borcu: 1500 yazar ve debt of parent yazmaz', () => {
    runProgram("daycare_tracker.ts", {"args": ["add-child", "Ali"]});
    runProgram("daycare_tracker.ts", {"args": ["add-parent", "1", "Ayşe"]});
    runProgram("daycare_tracker.ts", {"args": ["set-fee", "1", "1500"]});
    runProgram("daycare_tracker.ts", {"args": ["bill", "2026-03"]});
    runProgram("daycare_tracker.ts", {"args": ["debt", "1"], "shows": ["1 numaralı velinin borcu: 1500"], "hides": ["debt of parent"]});
  });
  it('fazla ödeme 1 numaralı velinin borcu: -500 olarak görünür, sonraki faturadan düşülür ve 1 numaralı velinin borcu: 1000 olur', () => {
    runProgram("daycare_tracker.ts", {"args": ["add-child", "Ali"]});
    runProgram("daycare_tracker.ts", {"args": ["add-parent", "1", "Ayşe"]});
    runProgram("daycare_tracker.ts", {"args": ["set-fee", "1", "1500"]});
    runProgram("daycare_tracker.ts", {"args": ["bill", "2026-03"]});
    runProgram("daycare_tracker.ts", {"args": ["pay", "1", "2000"]});
    runProgram("daycare_tracker.ts", {"args": ["debt", "1"], "shows": ["1 numaralı velinin borcu: -500"]});
    runProgram("daycare_tracker.ts", {"args": ["bill", "2026-04"]});
    runProgram("daycare_tracker.ts", {"args": ["debt", "1"], "shows": ["1 numaralı velinin borcu: 1000"]});
  });
  it('10 TL dakika ücreti, 18:00 kapanış ve 18:20 alış için 1 numaralı velinin borcu: 200 yazar', () => {
    runProgram("daycare_tracker.ts", {"args": ["add-child", "Ali"]});
    runProgram("daycare_tracker.ts", {"args": ["add-parent", "1", "Ayşe"]});
    runProgram("daycare_tracker.ts", {"args": ["add-pickup", "1", "Mehmet"]});
    runProgram("daycare_tracker.ts", {"args": ["set-late-fee", "10", "18:00"]});
    runProgram("daycare_tracker.ts", {"args": ["pickup", "1", "Mehmet", "18:20"]});
    runProgram("daycare_tracker.ts", {"args": ["debt", "1"], "shows": ["1 numaralı velinin borcu: 200"]});
  });
  it('--data kayit.json verilince kayıtlar bu dosyaya yazılır ve dosyada Ali bulunur', () => {
    runProgram("daycare_tracker.ts", {"args": ["--data", "kayit.json", "add-child", "Ali"], "creates": {"kayit.json": ["Ali"]}});
  });
  it('show gün verilince yalnız o günün geliş ve alışları listelenir; gün verilmezse iki günün kayıtları da gösterilir', () => {
    runProgram("daycare_tracker.ts", {"args": ["add-child", "Ali"]});
    runProgram("daycare_tracker.ts", {"args": ["add-pickup", "1", "Mehmet"]});
    runProgram("daycare_tracker.ts", {"args": ["arrive", "1", "2026-03-15", "08:15"]});
    runProgram("daycare_tracker.ts", {"args": ["arrive", "1", "2026-03-16", "08:20"]});
    runProgram("daycare_tracker.ts", {"args": ["pickup", "1", "Mehmet", "2026-03-15", "17:40"]});
    runProgram("daycare_tracker.ts", {"args": ["show", "2026-03-15"], "shows": ["Ali", "Geliş: Ali 2026-03-15 08:15", "Alış: Ali, Mehmet tarafından 2026-03-15 17:40"], "hides": ["2026-03-16"]});
    runProgram("daycare_tracker.ts", {"args": ["show"], "shows": ["Geliş: Ali 2026-03-16 08:20", "Geliş: Ali 2026-03-15 08:15"]});
  });
  it('tarihi olmayan eski geliş kaydı silinmez, show içinde Geliş: Ali tarihsiz 08:15 diye görünür ve yeni geliş bugünün tarihiyle eklenir', () => {
    runProgram("daycare_tracker.ts", {"files": {"kres_kayitlari.json": "{\"nextChildId\":2,\"nextParentId\":1,\"children\":[{\"id\":1,\"name\":\"Ali\",\"pickupPersons\":[],\"allergies\":[],\"monthlyFee\":null,\"billedMonths\":[],\"balance\":0}],\"parents\":[],\"arrivals\":[{\"childId\":1,\"time\":\"08:15\"}],\"pickups\":[],\"closingTime\":null,\"latePerMinute\":0}"}, "args": ["show"], "shows": ["Geliş: Ali tarihsiz 08:15"]});
    runProgram("daycare_tracker.ts", {"args": ["arrive", "1", "08:20"]});
    runProgram("daycare_tracker.ts", {"args": ["show"], "shows": ["Geliş: Ali tarihsiz 08:15", "Geliş: Ali {today} 08:20"]});
  });
  it('bilinmeyen komut debtt 1 ekrana Bilinmeyen komut: debtt yazar, çıkış kodu 2 olur, ekrana Kayıtlı çocuk yok. yazar ve çocuk kaydetmez', () => {
    runProgram("daycare_tracker.ts", {"args": ["debtt", "1"], "exit_code": 2, "shows": ["Bilinmeyen komut: debtt"]});
    runProgram("daycare_tracker.ts", {"args": ["show"], "shows": ["Kayıtlı çocuk yok."]});
  });
  it('bilinmeyen komut mevcut kayıtları değiştirmez: debtt 1 sonrası show geliş kaydını gösterir ve 2. 1 adında çocuk oluşmaz', () => {
    runProgram("daycare_tracker.ts", {"args": ["add-child", "Ali"]});
    runProgram("daycare_tracker.ts", {"args": ["arrive", "1", "08:15"]});
    runProgram("daycare_tracker.ts", {"args": ["debtt", "1"], "exit_code": 2, "shows": ["Bilinmeyen komut: debtt"]});
    runProgram("daycare_tracker.ts", {"args": ["show"], "shows": ["Geliş: Ali {today} 08:15"], "hides": ["2. 1 |"]});
  });
  it('geç alma ücreti yalnızca alış saatine göre hesaplanır: 2026-03-14 geliş ve 2026-03-15 18:20 alış, 18:00 kapanışta borç 200 olur', () => {
    runProgram("daycare_tracker.ts", {"args": ["add-child", "Ali"]});
    runProgram("daycare_tracker.ts", {"args": ["add-parent", "1", "Ayşe"]});
    runProgram("daycare_tracker.ts", {"args": ["add-pickup", "1", "Mehmet"]});
    runProgram("daycare_tracker.ts", {"args": ["set-late-fee", "10", "18:00"]});
    runProgram("daycare_tracker.ts", {"args": ["arrive", "1", "2026-03-14", "08:15"]});
    runProgram("daycare_tracker.ts", {"args": ["pickup", "1", "Mehmet", "2026-03-15", "18:20"]});
    runProgram("daycare_tracker.ts", {"args": ["debt", "1"], "shows": ["1 numaralı velinin borcu: 200"]});
  });
});
