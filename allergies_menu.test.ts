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
  it('tarihi olan geliş kaydı deserialize ile okunurken date alanı aynen kalır', () => {
    const d = deserialize(JSON.stringify({ ...emptyData(), arrivals: [{ childId: 1, time: '08:15', date: '2026-12-30' }] }));
    expect(d.arrivals).toEqual([{ childId: 1, time: '08:15', date: '2026-12-30' }]);
  });
  it('tarihi olmayan eski geliş kaydı silinmez: childId ve time korunur, date alanı yoktur', () => {
    const d = deserialize(JSON.stringify({ ...emptyData(), arrivals: [{ childId: 1, time: '08:15' }] }));
    expect(d.arrivals).toHaveLength(1);
    expect(d.arrivals[0].childId).toBe(1);
    expect(d.arrivals[0].time).toBe('08:15');
    expect(d.arrivals[0].date).toBeUndefined();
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
  it('arrive, arrivals listesine childId, time (HH:MM, örn. 08:15) ve date (YYYY-MM-DD, örn. 2026-12-30) olarak kayıt ekler', () => {
    const d = emptyData();
    const id = new Registry(d).addChild('Ali');
    new Attendance(d).arrive(id, '08:15', '2026-12-30');
    expect(d.arrivals).toEqual([{ childId: 1, time: '08:15', date: '2026-12-30' }]);
  });
  it('izinli kişi pickUp ile alırsa pickups listesine childId, collector, time (örn. 17:40) ve date (örn. 2026-12-30) eklenir', () => {
    const d = emptyData();
    const r = new Registry(d);
    const id = r.addChild('Ali');
    r.addPickupPerson(id, 'Mehmet');
    new Attendance(d).pickUp(id, 'Mehmet', '17:40', '2026-12-30');
    expect(d.pickups).toEqual([{ childId: 1, collector: 'Mehmet', time: '17:40', date: '2026-12-30' }]);
  });
  it('izinli olmayan birine pickUp Error fırlatır ve pickups listesine hiçbir kayıt eklenmez', () => {
    const d = emptyData();
    const r = new Registry(d);
    const id = r.addChild('Ali');
    r.addPickupPerson(id, 'Mehmet');
    const att = new Attendance(d);
    expect(() => att.pickUp(id, 'Eve', '17:40')).toThrow(Error);
    expect(d.pickups).toEqual([]);
  });
  it('arrive geçersiz tarihte (2026-13-01 veya 2026-02-30) RangeError fırlatır ve arrivals listesine kayıt eklenmez', () => {
    const d = emptyData();
    const id = new Registry(d).addChild('Ali');
    const att = new Attendance(d);
    expect(() => att.arrive(id, '08:15', '2026-13-01')).toThrow(RangeError);
    expect(() => att.arrive(id, '08:15', '2026-02-30')).toThrow(RangeError);
    expect(d.arrivals).toEqual([]);
  });
  it('2028-02-29 geçerli bir tarihtir ve arrive ile kabul edilir; 2027-02-29 RangeError fırlatır', () => {
    const d = emptyData();
    const id = new Registry(d).addChild('Ali');
    const att = new Attendance(d);
    att.arrive(id, '08:15', '2028-02-29');
    expect(d.arrivals).toEqual([{ childId: 1, time: '08:15', date: '2028-02-29' }]);
    expect(() => att.arrive(id, '08:15', '2027-02-29')).toThrow(RangeError);
  });
  it('pickUp geçersiz tarihte (2026-04-31) RangeError fırlatır ve pickups listesine kayıt eklenmez', () => {
    const d = emptyData();
    const r = new Registry(d);
    const id = r.addChild('Ali');
    r.addPickupPerson(id, 'Mehmet');
    expect(() => new Attendance(d).pickUp(id, 'Mehmet', '17:40', '2026-04-31')).toThrow(RangeError);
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
  it('ödeme sonrası bakiye kuruşa yuvarlanır: 4000 borçtan pay 33.335 sonrası 3966.67, ikinci ödemeden sonra 3933.34', () => {
    const { cid, pid, b } = setup();
    b.setMonthlyFee(cid, 4000);
    b.bill('2026-03');
    b.pay(pid, 33.335);
    expect(b.debt(pid)).toBe(3966.67);
    b.pay(pid, 33.335);
    expect(b.debt(pid)).toBe(3933.34);
  });
  it('pay tutarı 0 ise RangeError fırlatır ve borç değişmez', () => {
    const { cid, pid, b } = setup();
    b.setMonthlyFee(cid, 1500);
    b.bill('2026-03');
    expect(() => b.pay(pid, 0)).toThrow(RangeError);
    expect(b.debt(pid)).toBe(1500);
  });
  it('bill geçersiz ay 2026-13 ile RangeError fırlatır ve hiçbir borç eklenmez', () => {
    const { cid, pid, b } = setup();
    b.setMonthlyFee(cid, 1500);
    expect(() => b.bill('2026-13')).toThrow(RangeError);
    expect(b.debt(pid)).toBe(0);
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
  it('geliş tarihi ve saati yeniden başlatmadan sonra show ile görünür: Geliş: Ali 2026-12-30 08:15', () => {
    runProgram("daycare_tracker.ts", {"args": ["add-child", "Ali"]});
    runProgram("daycare_tracker.ts", {"args": ["arrive", "1", "2026-12-30", "08:15"]});
    runProgram("daycare_tracker.ts", {"args": ["show"], "shows": ["Geliş: Ali 2026-12-30 08:15"]});
  });
  it('izinli kişinin alışı yeniden başlatmadan sonra show ile görünür: Alış: Ali, Mehmet Kaya tarafından, 2026-12-30 17:40', () => {
    runProgram("daycare_tracker.ts", {"args": ["add-child", "Ali"]});
    runProgram("daycare_tracker.ts", {"args": ["add-pickup", "1", "Mehmet Kaya"]});
    runProgram("daycare_tracker.ts", {"args": ["pickup", "1", "Mehmet Kaya", "2026-12-30", "17:40"]});
    runProgram("daycare_tracker.ts", {"args": ["show"], "shows": ["Alış: Ali, Mehmet Kaya tarafından, 2026-12-30 17:40"]});
  });
  it('izinli olmayan Eve için pickup çıkış kodu 2 ile reddedilir; show Alış: Ali, Eve tarafından yazmaz, Geliş: Ali 2026-12-30 08:15 gösterir', () => {
    runProgram("daycare_tracker.ts", {"args": ["add-child", "Ali"]});
    runProgram("daycare_tracker.ts", {"args": ["add-pickup", "1", "Mehmet"]});
    runProgram("daycare_tracker.ts", {"args": ["arrive", "1", "2026-12-30", "08:15"]});
    runProgram("daycare_tracker.ts", {"args": ["pickup", "1", "Eve", "2026-12-30", "17:40"], "exit_code": 2});
    runProgram("daycare_tracker.ts", {"args": ["show"], "shows": ["Geliş: Ali 2026-12-30 08:15"], "hides": ["Alış: Ali, Eve tarafından"]});
  });
  it('menu komutu alerjisi olan çocuğu ve eşleşen yemeği gösterir, eşleşmeyen pilav yemeğini göstermez', () => {
    runProgram("daycare_tracker.ts", {"args": ["add-child", "Ali"]});
    runProgram("daycare_tracker.ts", {"args": ["allergy", "1", "Süt"]});
    runProgram("daycare_tracker.ts", {"args": ["menu", "süt çorbası,pilav"], "shows": ["Ali", "süt çorbası"], "hides": ["pilav"]});
  });
  it('aylık ücret faturalanınca debt komutu 1 numaralı velinin borcu: 1500 yazar', () => {
    runProgram("daycare_tracker.ts", {"args": ["add-child", "Ali"]});
    runProgram("daycare_tracker.ts", {"args": ["add-parent", "1", "Ayşe"]});
    runProgram("daycare_tracker.ts", {"args": ["set-fee", "1", "1500"]});
    runProgram("daycare_tracker.ts", {"args": ["bill", "2026-03"]});
    runProgram("daycare_tracker.ts", {"args": ["debt", "1"], "shows": ["1 numaralı velinin borcu: 1500"]});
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
  it('arrive tarih vermezse bugünün yerel tarihi kaydedilir: show Geliş: Ali {today} 08:15 yazar', () => {
    runProgram("daycare_tracker.ts", {"args": ["add-child", "Ali"]});
    runProgram("daycare_tracker.ts", {"args": ["arrive", "1", "08:15"]});
    runProgram("daycare_tracker.ts", {"args": ["show"], "shows": ["Geliş: Ali {today} 08:15"]});
  });
  it('pickup tarih vermezse bugünün tarihi kaydedilir: show Alış: Ali, Mehmet tarafından, {today} 17:40 yazar', () => {
    runProgram("daycare_tracker.ts", {"args": ["add-child", "Ali"]});
    runProgram("daycare_tracker.ts", {"args": ["add-pickup", "1", "Mehmet"]});
    runProgram("daycare_tracker.ts", {"args": ["pickup", "1", "Mehmet", "17:40"]});
    runProgram("daycare_tracker.ts", {"args": ["show"], "shows": ["Alış: Ali, Mehmet tarafından, {today} 17:40"]});
  });
  it('show 2026-12-30 çocuk listesini ve yalnız o günün geliş ve alışlarını gösterir; 2026-12-31 kaydı gösterilmez', () => {
    runProgram("daycare_tracker.ts", {"args": ["add-child", "Ali"]});
    runProgram("daycare_tracker.ts", {"args": ["arrive", "1", "2026-12-30", "08:15"]});
    runProgram("daycare_tracker.ts", {"args": ["arrive", "1", "2026-12-31", "09:00"]});
    runProgram("daycare_tracker.ts", {"args": ["show", "2026-12-30"], "shows": ["1. Ali |", "Geliş: Ali 2026-12-30 08:15"], "hides": ["2026-12-31"]});
  });
  it('show tarihi verilmezse tüm günlerin geliş kayıtlarını tarihleriyle birlikte gösterir', () => {
    runProgram("daycare_tracker.ts", {"args": ["add-child", "Ali"]});
    runProgram("daycare_tracker.ts", {"args": ["arrive", "1", "2026-12-30", "08:15"]});
    runProgram("daycare_tracker.ts", {"args": ["arrive", "1", "2026-12-31", "09:00"]});
    runProgram("daycare_tracker.ts", {"args": ["show"], "shows": ["Geliş: Ali 2026-12-30 08:15", "Geliş: Ali 2026-12-31 09:00"]});
  });
  it('tarihi olmayan eski geliş kaydı silinmez; show onu tarihsiz diye gösterir ve sonraki açılışta da görünür', () => {
    runProgram("daycare_tracker.ts", {"args": ["show"], "files": {"kres_kayitlari.json": "{\"nextChildId\":2,\"nextParentId\":1,\"children\":[{\"id\":1,\"name\":\"Ali\",\"pickupPersons\":[],\"allergies\":[],\"monthlyFee\":null,\"billedMonths\":[],\"balance\":0}],\"parents\":[],\"arrivals\":[{\"childId\":1,\"time\":\"08:15\"}],\"pickups\":[],\"closingTime\":null,\"latePerMinute\":0}"}, "shows": ["Geliş: Ali tarihsiz 08:15"]});
    runProgram("daycare_tracker.ts", {"args": ["show"], "shows": ["Geliş: Ali tarihsiz 08:15"]});
  });
  it('tanınmayan komut debtt 1 Bilinmeyen komut: debtt yazar, çıkış kodu 2 olur ve yeni çocuk eklenmez', () => {
    runProgram("daycare_tracker.ts", {"args": ["add-child", "Ali"]});
    runProgram("daycare_tracker.ts", {"args": ["debtt", "1"], "exit_code": 2, "shows": ["Bilinmeyen komut: debtt"]});
    runProgram("daycare_tracker.ts", {"args": ["show"], "shows": ["1. Ali |"], "hides": ["2. 1 |"]});
  });
  it('geçersiz tarihli geliş (2026-13-01) çıkış kodu 2 ile reddedilir ve hiçbir geliş kaydedilmez', () => {
    runProgram("daycare_tracker.ts", {"args": ["add-child", "Ali"]});
    runProgram("daycare_tracker.ts", {"args": ["arrive", "1", "2026-13-01", "08:15"], "exit_code": 2});
    runProgram("daycare_tracker.ts", {"args": ["show"], "shows": ["1. Ali |"], "hides": ["Geliş:"]});
  });
  it('bill 2026-13 çıkış kodu 2 ile reddedilir; borç 0 kalır, 1 numaralı velinin borcu: 0 yazar', () => {
    runProgram("daycare_tracker.ts", {"args": ["add-child", "Ali"]});
    runProgram("daycare_tracker.ts", {"args": ["add-parent", "1", "Ayşe"]});
    runProgram("daycare_tracker.ts", {"args": ["set-fee", "1", "1500"]});
    runProgram("daycare_tracker.ts", {"args": ["bill", "2026-13"], "exit_code": 2});
    runProgram("daycare_tracker.ts", {"args": ["debt", "1"], "shows": ["1 numaralı velinin borcu: 0"]});
  });
  it('pay 1 0 çıkış kodu 2 ile reddedilir; borç 1500 olarak kalır', () => {
    runProgram("daycare_tracker.ts", {"args": ["add-child", "Ali"]});
    runProgram("daycare_tracker.ts", {"args": ["add-parent", "1", "Ayşe"]});
    runProgram("daycare_tracker.ts", {"args": ["set-fee", "1", "1500"]});
    runProgram("daycare_tracker.ts", {"args": ["bill", "2026-03"]});
    runProgram("daycare_tracker.ts", {"args": ["pay", "1", "0"], "exit_code": 2});
    runProgram("daycare_tracker.ts", {"args": ["debt", "1"], "shows": ["1 numaralı velinin borcu: 1500"]});
  });
  it('ödeme kuruşa yuvarlanır: 4000 borçtan pay 1 33.335 sonrası 3966.67, ikinci ödemeden sonra 3933.34 yazar', () => {
    runProgram("daycare_tracker.ts", {"args": ["add-child", "Ali"]});
    runProgram("daycare_tracker.ts", {"args": ["add-parent", "1", "Ayşe"]});
    runProgram("daycare_tracker.ts", {"args": ["set-fee", "1", "4000"]});
    runProgram("daycare_tracker.ts", {"args": ["bill", "2026-03"]});
    runProgram("daycare_tracker.ts", {"args": ["pay", "1", "33.335"], "shows": ["1 numaralı velinin borcu: 3966.67"]});
    runProgram("daycare_tracker.ts", {"args": ["pay", "1", "33.335"], "shows": ["1 numaralı velinin borcu: 3933.34"]});
  });
  it('geç alma ücreti tarihli alışta da yalnız alış saatine göre hesaplanır: 18:20 alış, 10 dakika ücretinde borç 200', () => {
    runProgram("daycare_tracker.ts", {"args": ["add-child", "Ali"]});
    runProgram("daycare_tracker.ts", {"args": ["add-parent", "1", "Ayşe"]});
    runProgram("daycare_tracker.ts", {"args": ["add-pickup", "1", "Mehmet"]});
    runProgram("daycare_tracker.ts", {"args": ["set-late-fee", "10", "18:00"]});
    runProgram("daycare_tracker.ts", {"args": ["pickup", "1", "Mehmet", "2026-12-30", "18:20"]});
    runProgram("daycare_tracker.ts", {"args": ["debt", "1"], "shows": ["1 numaralı velinin borcu: 200"]});
  });
});
