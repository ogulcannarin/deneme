import { describe, it, expect } from 'vitest';
import { Lesson } from './lesson_record';
import { LessonRepo, NotFoundError } from './lesson_repo';
import { LessonService } from './lesson_service';

describe('Lesson', () => {
  it('geçerli kod, başlık ve koltuk sayısı alanlarda aynen tutulur', () => {
    const l = new Lesson('MAT101', 'Matematik', 30);
    expect(l.code).toBe('MAT101');
    expect(l.title).toBe('Matematik');
    expect(l.seats).toBe(30);
  });
  it('kod üç büyük harf ve üç rakam değilse RangeError fırlatır', () => {
    for (const code of ['mat101', 'MAT10', 'MAT1010', 'MA1101', 'MAT1A1', 'MAT 101', 'ABCD12']) {
      expect(() => new Lesson(code, 'Ders', 1)).toThrow(RangeError);
    }
  });
  it('kod tam üç büyük harf ve üç rakamdan oluşuyorsa kabul edilir', () => {
    expect(new Lesson('ABC123', 'Ders', 1).code).toBe('ABC123');
    expect(new Lesson('ZZZ000', 'Ders', 1).code).toBe('ZZZ000');
  });
  it('başlık boş string ise RangeError fırlatır', () => {
    expect(() => new Lesson('MAT101', '', 1)).toThrow(RangeError);
  });
  it('başlık boş değilse kabul edilir', () => {
    expect(new Lesson('MAT101', 'A', 1).title).toBe('A');
  });
  it('koltuk sayısı 0 veya negatifse RangeError fırlatır', () => {
    expect(() => new Lesson('MAT101', 'Ders', 0)).toThrow(RangeError);
    expect(() => new Lesson('MAT101', 'Ders', -1)).toThrow(RangeError);
  });
  it('koltuk sayısı tam olarak 1 kabul edilir', () => {
    expect(new Lesson('MAT101', 'Ders', 1).seats).toBe(1);
  });
  it('koltuk sayısı tam sayı değilse RangeError fırlatır', () => {
    expect(() => new Lesson('MAT101', 'Ders', 1.5)).toThrow(RangeError);
  });
});

describe('LessonRepo', () => {
  it('yeni depo boş ve codes boş dizi döndürür', () => {
    expect(new LessonRepo().codes()).toEqual([]);
  });
  it('add aynı kodlu ikinci dersi RangeError ile reddeder', () => {
    const repo = new LessonRepo();
    repo.add(new Lesson('AAA100', 'Ders', 2));
    expect(() => repo.add(new Lesson('AAA100', 'Başka', 3))).toThrow(RangeError);
  });
  it('get kayıtlı dersi kodu ve alanlarıyla döndürür', () => {
    const repo = new LessonRepo();
    repo.add(new Lesson('MAT101', 'Matematik', 30));
    const l = repo.get('MAT101');
    expect(l.code).toBe('MAT101');
    expect(l.title).toBe('Matematik');
    expect(l.seats).toBe(30);
  });
  it('get kayıtlı olmayan kod için NotFoundError fırlatır', () => {
    expect(() => new LessonRepo().get('AAA100')).toThrow(NotFoundError);
  });
  it('NotFoundError bir Error alt sınıfıdır', () => {
    expect(new NotFoundError('x')).toBeInstanceOf(Error);
  });
  it('codes tüm kodları sıralı döndürür', () => {
    const repo = new LessonRepo();
    repo.add(new Lesson('MAT102', 'B', 2));
    repo.add(new Lesson('AAA100', 'A', 2));
    repo.add(new Lesson('MAT101', 'C', 2));
    expect(repo.codes()).toEqual(['AAA100', 'MAT101', 'MAT102']);
  });
  it('students yeni dersin boş listesini döndürür', () => {
    const repo = new LessonRepo();
    repo.add(new Lesson('AAA100', 'A', 2));
    expect(repo.students('AAA100')).toEqual([]);
  });
  it('students kayıtlı öğrencileri sıralı döndürür', () => {
    const repo = new LessonRepo();
    repo.add(new Lesson('AAA100', 'A', 2));
    repo.setStudents('AAA100', ['zeynep', 'ali']);
    expect(repo.students('AAA100')).toEqual(['ali', 'zeynep']);
  });
  it('students ve setStudents kayıtlı olmayan ders için NotFoundError fırlatır', () => {
    const repo = new LessonRepo();
    expect(() => repo.students('AAA100')).toThrow(NotFoundError);
    expect(() => repo.setStudents('AAA100', ['ali'])).toThrow(NotFoundError);
  });
  it('setStudents öğrenci listesini verilen listeyle değiştirir', () => {
    const repo = new LessonRepo();
    repo.add(new Lesson('AAA100', 'A', 2));
    repo.setStudents('AAA100', ['ali']);
    repo.setStudents('AAA100', ['veli']);
    expect(repo.students('AAA100')).toEqual(['veli']);
  });
  it('setStudents kural denetlemez: koltuktan fazla öğrenciyi saklar', () => {
    const repo = new LessonRepo();
    repo.add(new Lesson('AAA100', 'A', 1));
    repo.setStudents('AAA100', ['ali', 'veli']);
    expect(repo.students('AAA100')).toEqual(['ali', 'veli']);
  });
  it('snapshot dersleri koda göre sıralar ve alan sırası code, seats, students, title olur', () => {
    const repo = new LessonRepo();
    repo.add(new Lesson('MAT101', 'Matematik', 30));
    repo.add(new Lesson('AAA100', 'Algoritma', 2));
    repo.setStudents('MAT101', ['zeynep', 'ali']);
    expect(repo.snapshot()).toBe(`{"lessons":[{"code":"AAA100","seats":2,"students":[],"title":"Algoritma"},{"code":"MAT101","seats":30,"students":["ali","zeynep"],"title":"Matematik"}]}`);
  });
  it('boş depo için snapshot yalnız boş lessons listesi içeren JSON döndürür', () => {
    expect(new LessonRepo().snapshot()).toBe(`{"lessons":[]}`);
  });
  it('restore snapshot çıktısını aynı derslerle yeni bir depo olarak geri yükler', () => {
    const repo = new LessonRepo();
    repo.add(new Lesson('MAT101', 'Matematik', 30));
    repo.add(new Lesson('AAA100', 'Algoritma', 2));
    repo.setStudents('MAT101', ['zeynep', 'ali']);
    const text = repo.snapshot();
    const restored = LessonRepo.restore(text);
    expect(restored.snapshot()).toBe(text);
    expect(restored.students('MAT101')).toEqual(['ali', 'zeynep']);
    expect(restored.codes()).toEqual(['AAA100', 'MAT101']);
  });
  it('restore JSON değilse RangeError fırlatır', () => {
    expect(() => LessonRepo.restore('abc')).toThrow(RangeError);
  });
  it('restore yapısı yanlış metinleri RangeError ile reddeder', () => {
    for (const text of ['[]', '{}', '{"lessons":"x"}', '{"lessons":[5]}', 'null']) {
      expect(() => LessonRepo.restore(text)).toThrow(RangeError);
    }
  });
  it('restore geçersiz ders içeren metni RangeError ile reddeder', () => {
    const bad = [
      '{"lessons":[{"code":"aa","seats":1,"students":[],"title":"T"}]}',
      '{"lessons":[{"code":"AAA100","seats":0,"students":[],"title":"T"}]}',
      '{"lessons":[{"code":"AAA100","seats":1,"students":[],"title":""}]}',
    ];
    for (const text of bad) {
      expect(() => LessonRepo.restore(text)).toThrow(RangeError);
    }
  });
  it('restore aynı kodu iki kez içeren metni RangeError ile reddeder', () => {
    const text = '{"lessons":[{"code":"AAA100","seats":1,"students":[],"title":"A"},{"code":"AAA100","seats":2,"students":[],"title":"B"}]}';
    expect(() => LessonRepo.restore(text)).toThrow(RangeError);
  });
  it('restore boş ders listesini kabul eder', () => {
    expect(LessonRepo.restore('{"lessons":[]}').codes()).toEqual([]);
  });
  it('restore alan sırası farklı girdiyi kabul edip snapshot ile kanonik biçimde yazar', () => {
    const text = '{"lessons":[{"title":"Algoritma","students":["ali"],"seats":2,"code":"AAA100"}]}';
    expect(LessonRepo.restore(text).snapshot()).toBe('{"lessons":[{"code":"AAA100","seats":2,"students":["ali"],"title":"Algoritma"}]}');
  });
});

describe('LessonService', () => {
  it('constructor repo alanını public olarak tutar', () => {
    const repo = new LessonRepo();
    const service = new LessonService(repo);
    expect(service.repo).toBe(repo);
  });
  it('openLesson dersi oluşturup depoya ekler ve döndürür', () => {
    const repo = new LessonRepo();
    const service = new LessonService(repo);
    const l = service.openLesson('MAT101', 'Matematik', 30);
    expect(l.code).toBe('MAT101');
    expect(repo.get('MAT101').title).toBe('Matematik');
  });
  it('openLesson geçersiz kod için RangeError fırlatır', () => {
    const service = new LessonService(new LessonRepo());
    expect(() => service.openLesson('mat101', 'Matematik', 30)).toThrow(RangeError);
  });
  it('openLesson aynı kodla ikinci kez RangeError fırlatır', () => {
    const service = new LessonService(new LessonRepo());
    service.openLesson('MAT101', 'Matematik', 30);
    expect(() => service.openLesson('MAT101', 'Başka', 10)).toThrow(RangeError);
  });
  it('enroll öğrenciyi derse ekler', () => {
    const service = new LessonService(new LessonRepo());
    service.openLesson('AAA100', 'A', 2);
    service.enroll('AAA100', 'ali');
    expect(service.repo.students('AAA100')).toEqual(['ali']);
  });
  it('enroll olmayan ders için NotFoundError fırlatır', () => {
    const service = new LessonService(new LessonRepo());
    expect(() => service.enroll('AAA100', 'ali')).toThrow(NotFoundError);
  });
  it('enroll boş öğrenci adını RangeError ile reddeder', () => {
    const service = new LessonService(new LessonRepo());
    service.openLesson('AAA100', 'A', 2);
    expect(() => service.enroll('AAA100', '')).toThrow(RangeError);
  });
  it('enroll zaten kayıtlı öğrenciyi RangeError ile reddeder', () => {
    const service = new LessonService(new LessonRepo());
    service.openLesson('AAA100', 'A', 3);
    service.enroll('AAA100', 'ali');
    expect(() => service.enroll('AAA100', 'ali')).toThrow(RangeError);
  });
  it('enroll koltuk sayısı kadar öğrenciye izin verir, fazlasını RangeError ile reddeder', () => {
    const service = new LessonService(new LessonRepo());
    service.openLesson('AAA100', 'A', 2);
    service.enroll('AAA100', 'ali');
    service.enroll('AAA100', 'veli');
    expect(() => service.enroll('AAA100', 'can')).toThrow(RangeError);
    expect(service.repo.students('AAA100')).toEqual(['ali', 'veli']);
  });
  it('enroll öğrenci üç derse kayıtlıysa dördüncü derse RangeError fırlatır', () => {
    const service = new LessonService(new LessonRepo());
    for (const code of ['AAA100', 'AAA101', 'AAA102', 'AAA103']) {
      service.openLesson(code, 'Ders', 5);
    }
    service.enroll('AAA100', 'ali');
    service.enroll('AAA101', 'ali');
    service.enroll('AAA102', 'ali');
    expect(() => service.enroll('AAA103', 'ali')).toThrow(RangeError);
    expect(service.schedule('ali')).toEqual(['AAA100', 'AAA101', 'AAA102']);
  });
  it('enroll öğrenci iki derste iken üçüncü derse kaydını kabul eder', () => {
    const service = new LessonService(new LessonRepo());
    service.openLesson('AAA100', 'A', 5);
    service.openLesson('AAA101', 'B', 5);
    service.openLesson('AAA102', 'C', 5);
    service.enroll('AAA100', 'ali');
    service.enroll('AAA101', 'ali');
    service.enroll('AAA102', 'ali');
    expect(service.schedule('ali')).toEqual(['AAA100', 'AAA101', 'AAA102']);
  });
  it('drop kayıtlı öğrenciyi dersten çıkarır', () => {
    const service = new LessonService(new LessonRepo());
    service.openLesson('AAA100', 'A', 3);
    service.enroll('AAA100', 'ali');
    service.enroll('AAA100', 'veli');
    service.drop('AAA100', 'ali');
    expect(service.repo.students('AAA100')).toEqual(['veli']);
  });
  it('drop olmayan ders için NotFoundError fırlatır', () => {
    const service = new LessonService(new LessonRepo());
    expect(() => service.drop('AAA100', 'ali')).toThrow(NotFoundError);
  });
  it('drop kayıtlı olmayan öğrenci için RangeError fırlatır', () => {
    const service = new LessonService(new LessonRepo());
    service.openLesson('AAA100', 'A', 3);
    expect(() => service.drop('AAA100', 'ali')).toThrow(RangeError);
  });
  it('drop sonrası öğrencinin programı o dersi içermez', () => {
    const service = new LessonService(new LessonRepo());
    service.openLesson('AAA100', 'A', 3);
    service.enroll('AAA100', 'ali');
    service.drop('AAA100', 'ali');
    expect(service.schedule('ali')).toEqual([]);
  });
  it('schedule öğrencinin derslerini kodlarına göre sıralı döndürür', () => {
    const service = new LessonService(new LessonRepo());
    service.openLesson('MAT102', 'B', 3);
    service.openLesson('AAA100', 'A', 3);
    service.openLesson('MAT101', 'C', 3);
    service.enroll('MAT102', 'ali');
    service.enroll('AAA100', 'ali');
    expect(service.schedule('ali')).toEqual(['AAA100', 'MAT102']);
  });
  it('schedule hiç dersi olmayan öğrenci için boş dizi döndürür', () => {
    const service = new LessonService(new LessonRepo());
    service.openLesson('AAA100', 'A', 3);
    expect(service.schedule('nobody')).toEqual([]);
  });
  it('freeSeats kalan koltuk sayısını döndürür', () => {
    const service = new LessonService(new LessonRepo());
    service.openLesson('AAA100', 'A', 3);
    expect(service.freeSeats('AAA100')).toBe(3);
    service.enroll('AAA100', 'ali');
    expect(service.freeSeats('AAA100')).toBe(2);
  });
  it('freeSeats dolu derste 0 döndürür', () => {
    const service = new LessonService(new LessonRepo());
    service.openLesson('AAA100', 'A', 1);
    service.enroll('AAA100', 'ali');
    expect(service.freeSeats('AAA100')).toBe(0);
  });
  it('freeSeats olmayan ders için NotFoundError fırlatır', () => {
    const service = new LessonService(new LessonRepo());
    expect(() => service.freeSeats('AAA100')).toThrow(NotFoundError);
  });
});

describe('LessonService transfer', () => {
  function setup(): LessonService {
    const service = new LessonService(new LessonRepo());
    service.openLesson('AAA100', 'A', 3);
    service.openLesson('AAA101', 'B', 3);
    return service;
  }

  it('transfer öğrenciyi fromCode dersinden çıkarıp toCode dersine ekler', () => {
    const service = setup();
    service.enroll('AAA100', 'ali');
    service.transfer('ali', 'AAA100', 'AAA101');
    expect(service.repo.students('AAA100')).toEqual([]);
    expect(service.repo.students('AAA101')).toEqual(['ali']);
  });
  it('transfer başarılı olduğunda hiçbir değer döndürmez', () => {
    const service = setup();
    service.enroll('AAA100', 'ali');
    const result = service.transfer('ali', 'AAA100', 'AAA101');
    expect(result).toBeUndefined();
  });
  it('transfer yalnızca adı verilen öğrenciyi taşır, diğer öğrenciler fromCode dersinde kalır', () => {
    const service = setup();
    service.enroll('AAA100', 'ali');
    service.enroll('AAA100', 'veli');
    service.transfer('ali', 'AAA100', 'AAA101');
    expect(service.repo.students('AAA100')).toEqual(['veli']);
    expect(service.repo.students('AAA101')).toEqual(['ali']);
  });
  it('fromCode dersi yoksa transfer NotFoundError fırlatır', () => {
    const service = setup();
    expect(() => service.transfer('ali', 'AAA999', 'AAA101')).toThrow(NotFoundError);
  });
  it('toCode dersi yoksa transfer NotFoundError fırlatır ve öğrenci fromCode dersinde kalır', () => {
    const service = setup();
    service.enroll('AAA100', 'ali');
    expect(() => service.transfer('ali', 'AAA100', 'AAA999')).toThrow(NotFoundError);
    expect(service.repo.students('AAA100')).toEqual(['ali']);
  });
  it('öğrenci fromCode dersine kayıtlı değilse transfer RangeError fırlatır', () => {
    const service = setup();
    service.enroll('AAA101', 'veli');
    expect(() => service.transfer('ali', 'AAA100', 'AAA101')).toThrow(RangeError);
    expect(service.repo.students('AAA101')).toEqual(['veli']);
  });
  it('öğrenci zaten toCode dersine kayıtlıysa transfer RangeError fırlatır', () => {
    const service = setup();
    service.enroll('AAA100', 'ali');
    service.enroll('AAA101', 'ali');
    expect(() => service.transfer('ali', 'AAA100', 'AAA101')).toThrow(RangeError);
    expect(service.repo.students('AAA100')).toEqual(['ali']);
    expect(service.repo.students('AAA101')).toEqual(['ali']);
  });
  it('fromCode ile toCode aynıyken öğrenci o derse kayıtlıysa transfer RangeError fırlatır', () => {
    const service = setup();
    service.enroll('AAA100', 'ali');
    expect(() => service.transfer('ali', 'AAA100', 'AAA100')).toThrow(RangeError);
    expect(service.repo.students('AAA100')).toEqual(['ali']);
  });
  it('toCode doluysa (kayıt sayısı koltuk sayısına eşit) transfer RangeError fırlatır', () => {
    const service = new LessonService(new LessonRepo());
    service.openLesson('AAA100', 'A', 3);
    service.openLesson('AAA101', 'B', 1);
    service.enroll('AAA101', 'veli');
    service.enroll('AAA100', 'ali');
    expect(() => service.transfer('ali', 'AAA100', 'AAA101')).toThrow(RangeError);
    expect(service.repo.students('AAA100')).toEqual(['ali']);
    expect(service.repo.students('AAA101')).toEqual(['veli']);
  });
  it('toCode da tek boş koltuk kaldığında transfer kabul edilir', () => {
    const service = new LessonService(new LessonRepo());
    service.openLesson('AAA100', 'A', 3);
    service.openLesson('AAA101', 'B', 2);
    service.enroll('AAA101', 'veli');
    service.enroll('AAA100', 'ali');
    service.transfer('ali', 'AAA100', 'AAA101');
    expect(service.repo.students('AAA101')).toEqual(['ali', 'veli']);
    expect(service.repo.students('AAA100')).toEqual([]);
  });
  it('RangeError durumunda iki dersin kayıtları değişmez', () => {
    const service = setup();
    service.enroll('AAA100', 'ali');
    service.enroll('AAA101', 'ali');
    service.enroll('AAA101', 'veli');
    const before = service.repo.snapshot();
    expect(() => service.transfer('ali', 'AAA100', 'AAA101')).toThrow(RangeError);
    expect(service.repo.snapshot()).toBe(before);
  });
  it('NotFoundError durumunda iki dersin kayıtları değişmez', () => {
    const service = setup();
    service.enroll('AAA100', 'ali');
    const before = service.repo.snapshot();
    expect(() => service.transfer('ali', 'AAA100', 'AAA999')).toThrow(NotFoundError);
    expect(service.repo.snapshot()).toBe(before);
  });
  it('üç ders sınırı transfері engellemez ve öğrencinin ders sayısı değişmez', () => {
    const service = new LessonService(new LessonRepo());
    for (const code of ['AAA100', 'AAA101', 'AAA102', 'AAA103']) {
      service.openLesson(code, 'Ders', 3);
    }
    service.enroll('AAA100', 'ali');
    service.enroll('AAA101', 'ali');
    service.enroll('AAA102', 'ali');
    service.transfer('ali', 'AAA100', 'AAA103');
    expect(service.schedule('ali')).toEqual(['AAA101', 'AAA102', 'AAA103']);
  });
});

describe('LessonService setSeats', () => {
  it('açılmış dersin koltuk sayısı setSeats ile artırılabilir', () => {
    const service = new LessonService(new LessonRepo());
    service.openLesson('AAA100', 'A', 2);
    service.setSeats('AAA100', 5);
    expect(service.freeSeats('AAA100')).toBe(5);
    expect(service.repo.get('AAA100').seats).toBe(5);
  });
  it('açılmış dersin koltuk sayısı setSeats ile azaltılabilir', () => {
    const service = new LessonService(new LessonRepo());
    service.openLesson('AAA100', 'A', 5);
    service.enroll('AAA100', 'ali');
    service.setSeats('AAA100', 2);
    expect(service.freeSeats('AAA100')).toBe(1);
    expect(service.repo.get('AAA100').seats).toBe(2);
  });
  it('kayıtlı öğrenci sayısına eşit koltuk sayısı kabul edilir', () => {
    const service = new LessonService(new LessonRepo());
    service.openLesson('AAA100', 'A', 3);
    service.enroll('AAA100', 'ali');
    service.enroll('AAA100', 'veli');
    service.setSeats('AAA100', 2);
    expect(service.freeSeats('AAA100')).toBe(0);
    expect(service.repo.get('AAA100').seats).toBe(2);
  });
  it('kayıtlı öğrenci sayısının altındaki koltuk sayısı RangeError fırlatır ve koltuk ile kayıtlar değişmez', () => {
    const service = new LessonService(new LessonRepo());
    service.openLesson('AAA100', 'A', 3);
    service.enroll('AAA100', 'ali');
    service.enroll('AAA100', 'veli');
    const before = service.repo.snapshot();
    expect(() => service.setSeats('AAA100', 1)).toThrow(RangeError);
    expect(service.repo.snapshot()).toBe(before);
  });
  it('setSeats 0, negatif veya tam sayı olmayan değeri RangeError ile reddeder ve koltuk sayısı değişmez', () => {
    const service = new LessonService(new LessonRepo());
    service.openLesson('AAA100', 'A', 3);
    for (const seats of [0, -1, 1.5]) {
      expect(() => service.setSeats('AAA100', seats)).toThrow(RangeError);
    }
    expect(service.repo.get('AAA100').seats).toBe(3);
  });
  it('setSeats koltuk sayısını tam 1 olarak kabul eder', () => {
    const service = new LessonService(new LessonRepo());
    service.openLesson('AAA100', 'A', 3);
    service.setSeats('AAA100', 1);
    expect(service.repo.get('AAA100').seats).toBe(1);
  });
  it('setSeats açılmamış ders için NotFoundError fırlatır', () => {
    const service = new LessonService(new LessonRepo());
    expect(() => service.setSeats('AAA100', 3)).toThrow(NotFoundError);
  });
  it('setSeats sonrası snapshot yeni koltuk sayısını gösterir', () => {
    const service = new LessonService(new LessonRepo());
    service.openLesson('AAA100', 'A', 2);
    service.setSeats('AAA100', 4);
    expect(service.repo.snapshot()).toBe(`{"lessons":[{"code":"AAA100","seats":4,"students":[],"title":"A"}]}`);
  });
  it('setSeats ile artırılan koltuk sayısı yeni öğrenci kaydına izin verir ve sonrası dolu derste RangeError fırlatır', () => {
    const service = new LessonService(new LessonRepo());
    service.openLesson('AAA100', 'A', 1);
    service.setSeats('AAA100', 2);
    service.enroll('AAA100', 'ali');
    service.enroll('AAA100', 'veli');
    expect(service.repo.students('AAA100')).toEqual(['ali', 'veli']);
    expect(() => service.enroll('AAA100', 'can')).toThrow(RangeError);
  });
  it('setSeats dersin kodunu, başlığını ve kayıtlı öğrencilerini değiştirmez', () => {
    const service = new LessonService(new LessonRepo());
    service.openLesson('AAA100', 'Algoritma', 3);
    service.enroll('AAA100', 'ali');
    service.setSeats('AAA100', 5);
    const lesson = service.repo.get('AAA100');
    expect(lesson.code).toBe('AAA100');
    expect(lesson.title).toBe('Algoritma');
    expect(service.repo.students('AAA100')).toEqual(['ali']);
  });
  it('setSeats yalnız hedef dersin koltuk sayısını değiştirir', () => {
    const service = new LessonService(new LessonRepo());
    service.openLesson('AAA100', 'A', 2);
    service.openLesson('AAA101', 'B', 2);
    service.setSeats('AAA100', 4);
    expect(service.freeSeats('AAA100')).toBe(4);
    expect(service.freeSeats('AAA101')).toBe(2);
  });
});
