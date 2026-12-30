import { describe, it, expect } from 'vitest';
import { hashText } from './vcs_hash';
import { ObjectStore, NotFoundError, type Files } from './vcs_store';
import { splitLines, diffLines, applyOps, PatchError } from './vcs_diff';
import { mergeText, mergeFiles } from './vcs_merge';
import { History, type Commit } from './vcs_history';
import { Repository, RepoError } from './vcs_repo';

function fnvBytes(bytes: number[]): string {
  let h = 0x811c9dc5;
  for (const b of bytes) h = Math.imul(h ^ b, 0x01000193) >>> 0;
  return h.toString(16).padStart(8, '0');
}

let collisionPair: [string, string] | null = null;
function findCollision(): [string, string] {
  if (collisionPair !== null) return collisionPair;
  const seen = new Map<string, string>();
  for (let i = 0; i < 2000000; i++) {
    const s = 'k' + i;
    const h = hashText(s);
    const prev = seen.get(h);
    if (prev !== undefined) {
      const pair: [string, string] = [prev, s];
      collisionPair = pair;
      return pair;
    }
    seen.set(h, s);
  }
  throw new Error('no collision found');
}

function mk(id: string, parents: string[], time: number, files: Record<string, string> = {}): Commit {
  return { id, parents, files, message: id, author: 'ali', time };
}

function diamond(): History {
  const h = new History();
  h.add(mk('r', [], 1));
  h.add(mk('a', ['r'], 5));
  h.add(mk('b', ['r'], 3));
  h.add(mk('m', ['a', 'b'], 10));
  h.add(mk('z', [], 0));
  return h;
}

function baseRepo(): { r: Repository; c1: string } {
  const r = new Repository();
  r.write('a.txt', 'a\nb\nc\n');
  const c1 = r.commit('init', 'ali', 1);
  return { r, c1 };
}

function conflictRepo(): { r: Repository; mainId: string } {
  const { r } = baseRepo();
  r.branch('feat');
  r.checkout('feat');
  r.write('a.txt', 'a\nT\nc\n');
  r.commit('feat', 'ali', 2);
  r.checkout('main');
  r.write('a.txt', 'a\nO\nc\n');
  const mainId = r.commit('main', 'ali', 3);
  return { r, mainId };
}

describe('hashText', () => {
  it('hashText boş metin için 811c9dc5 döndürür', () => {
    expect(hashText('')).toBe('811c9dc5');
  });
  it('hashText a harfi için e40c292c döndürür', () => {
    expect(hashText('a')).toBe('e40c292c');
  });
  it('hashText her zaman küçük harfli 8 haneli onaltılık metin döndürür', () => {
    for (const s of ['', 'a', 'merhaba', 'x'.repeat(1000)]) {
      expect(hashText(s)).toMatch(/^[0-9a-f]{8}$/);
    }
  });
  it('hashText metni UTF-8 baytlarıyla FNV-1a özetler (é ve emoji için)', () => {
    expect(hashText('é')).toBe(fnvBytes([0xc3, 0xa9]));
    expect(hashText('\u{1F600}')).toBe(fnvBytes([0xf0, 0x9f, 0x98, 0x80]));
  });
});

describe('ObjectStore', () => {
  it('aynı içerik iki kez saklanınca aynı kimlik döner ve blob sayısı artmaz', () => {
    const s = new ObjectStore();
    const id1 = s.putBlob('merhaba\n');
    const id2 = s.putBlob('merhaba\n');
    expect(id2).toBe(id1);
    expect(s.blobCount()).toBe(1);
  });
  it('putBlob kimliği içeriğin hashText değeridir ve getBlob içeriği aynen döndürür', () => {
    const s = new ObjectStore();
    const id = s.putBlob('x');
    expect(id).toBe(hashText('x'));
    expect(s.getBlob(id)).toBe('x');
  });
  it('bilinmeyen blob kimliği için getBlob NotFoundError fırlatır', () => {
    const s = new ObjectStore();
    expect(() => s.getBlob('00000000')).toThrow(NotFoundError);
  });
  it('blobCount farklı içerikleri sayar', () => {
    const s = new ObjectStore();
    s.putBlob('a');
    s.putBlob('b');
    s.putBlob('a');
    expect(s.blobCount()).toBe(2);
  });
  it('aynı özetli farklı içerik kimliğine -1 eki alır ve eski içerik bozulmaz', () => {
    const [a, b] = findCollision();
    const s = new ObjectStore();
    const ida = s.putBlob(a);
    const idb = s.putBlob(b);
    expect(ida).toBe(hashText(a));
    expect(idb).toBe(hashText(a) + '-1');
    expect(s.getBlob(ida)).toBe(a);
    expect(s.getBlob(idb)).toBe(b);
    expect(s.putBlob(b)).toBe(idb);
    expect(s.blobCount()).toBe(2);
  });
});

describe('splitLines ve diffLines', () => {
  it('splitLines boş metin için boş liste döndürür', () => {
    expect(splitLines('')).toEqual([]);
  });
  it('splitLines parçaları newline ile bitirir, son parça newline içermeyebilir', () => {
    expect(splitLines('a\n')).toEqual(['a\n']);
    expect(splitLines('a\nb')).toEqual(['a\n', 'b']);
  });
  it('splitLines parçaları birleşince metin aynen çıkar ve carriage return satır parçasında kalır', () => {
    const t = 'x\n\ny\r\nz';
    expect(splitLines(t).join('')).toBe(t);
    expect(splitLines('a\r\nb')).toEqual(['a\r\n', 'b']);
  });
  it('aynı iki metnin farkı yalnız same satırlarından oluşur', () => {
    const ops = diffLines('a\nb\n', 'a\nb\n');
    expect(ops.filter((o) => o.kind === 'same').length).toBe(2);
    expect(ops.filter((o) => o.kind !== 'same').length).toBe(0);
  });
  it('değişen satırda önce del, sonra add gelir', () => {
    expect(diffLines('a\n', 'b\n')).toEqual([
      { kind: 'del', line: 'a\n' },
      { kind: 'add', line: 'b\n' },
    ]);
  });
  it('diffLines ekleme ve silme toplamı en az olan farkı verir', () => {
    const ops = diffLines('a\nb\nc\n', 'a\nx\nc\n');
    expect(ops.filter((o) => o.kind === 'same').length).toBe(2);
    expect(ops.filter((o) => o.kind === 'del').length).toBe(1);
    expect(ops.filter((o) => o.kind === 'add').length).toBe(1);
    const delIdx = ops.findIndex((o) => o.kind === 'del');
    const addIdx = ops.findIndex((o) => o.kind === 'add');
    expect(delIdx).toBeLessThan(addIdx);
  });
  it('tekrarlayan satırlarda diffLines en küçük farkı bulur', () => {
    const ops = diffLines('a\na\na\n', 'a\n');
    expect(ops.filter((o) => o.kind === 'same').length).toBe(1);
    expect(ops.filter((o) => o.kind === 'del').length).toBe(2);
    expect(ops.filter((o) => o.kind === 'add').length).toBe(0);
  });
  it('boş metinden eklenen satırlar add olarak döner', () => {
    const ops = diffLines('', 'a\nb\n');
    expect(ops.length).toBe(2);
    expect(ops.every((o) => o.kind === 'add')).toBe(true);
  });
});

describe('applyOps', () => {
  it('applyOps diffLines çıktısını uygulayıp ikinci metni yeniden üretir', () => {
    const pairs: [string, string][] = [
      ['a\nb\n', 'a\nx\nc\n'],
      ['', 'q'],
      ['q', ''],
      ['x\ny', 'x\nz\nw'],
    ];
    for (const [before, after] of pairs) {
      expect(applyOps(before, diffLines(before, after))).toBe(after);
    }
  });
  it('applyOps eşleşmeyen same satırında PatchError fırlatır', () => {
    expect(() => applyOps('a\n', [{ kind: 'same', line: 'b\n' }])).toThrow(PatchError);
  });
  it('applyOps metinde kalan fazla içerik varsa PatchError fırlatır', () => {
    expect(() => applyOps('a\nb\n', [{ kind: 'same', line: 'a\n' }])).toThrow(PatchError);
  });
  it('üç bin satırlık iki dosyanın farkı hesaplanır ve uygulanınca ikinci dosya çıkar', () => {
    const before = Array.from({ length: 3000 }, (_, i) => `satir ${i}\n`).join('');
    const after = Array.from({ length: 3000 }, (_, i) => (i % 10 === 0 ? `degisti ${i}\n` : `satir ${i}\n`)).join('');
    const ops = diffLines(before, after);
    expect(ops.filter((o) => o.kind === 'same').length).toBe(2700);
    expect(ops.filter((o) => o.kind === 'del').length).toBe(300);
    expect(ops.filter((o) => o.kind === 'add').length).toBe(300);
    expect(applyOps(before, ops)).toBe(after);
  });
});

describe('mergeText', () => {
  const base = 'a\nb\nc\n';
  it('yalnız bizim değiştirdiğimiz bölge bizden alınır ve çakışma olmaz', () => {
    expect(mergeText(base, 'a\nO\nc\n', base)).toEqual({ text: 'a\nO\nc\n', conflicts: 0 });
  });
  it('yalnız onların değiştirdiği bölge onlardan alınır ve çakışma olmaz', () => {
    expect(mergeText(base, base, 'a\nb\nT\n')).toEqual({ text: 'a\nb\nT\n', conflicts: 0 });
  });
  it('iki tarafın aynı değişikliği bir kez alınır ve çakışma olmaz', () => {
    expect(mergeText(base, 'a\nX\nc\n', 'a\nX\nc\n')).toEqual({ text: 'a\nX\nc\n', conflicts: 0 });
  });
  it('base satırıyla ayrılan iki farklı değişiklik çakışmadan birleşir', () => {
    expect(mergeText(base, 'A\nb\nc\n', 'a\nb\nC\n')).toEqual({ text: 'A\nb\nC\n', conflicts: 0 });
  });
  it('aynı satırdaki farklı değişiklik <<<<<<< ours ile başlayan işaretlerle yazılır ve bir çakışma sayılır', () => {
    expect(mergeText(base, 'a\nO\nc\n', 'a\nT\nc\n')).toEqual({
      text: 'a\n<<<<<<< ours\nO\n=======\nT\n>>>>>>> theirs\nc\n',
      conflicts: 1,
    });
  });
  it('birbirine değen farklı değişiklikler çakışma sayılır ve işaretler kendi satırlarında biter', () => {
    expect(mergeText(base, 'A\nb\nc\n', 'a\nB\nc\n')).toEqual({
      text: '<<<<<<< ours\nA\nb\n=======\na\nB\n>>>>>>> theirs\nc\n',
      conflicts: 1,
    });
  });
  it('işaretten önceki satır newline ile bitmiyorsa araya newline eklenir', () => {
    expect(mergeText('a\nb', 'a\nO', 'a\nT')).toEqual({
      text: 'a\n<<<<<<< ours\nO\n=======\nT\n>>>>>>> theirs\n',
      conflicts: 1,
    });
  });
  it('base ile aynı üç metin birleşince metin değişmez ve çakışma olmaz', () => {
    const t = 'x\ny\n';
    expect(mergeText(t, t, t)).toEqual({ text: t, conflicts: 0 });
  });
});

describe('mergeFiles', () => {
  it('yalnız bir tarafın eklediği dosya o taraftan alınır', () => {
    const base: Files = {};
    expect(mergeFiles(base, { 'n.txt': '1\n' }, {})).toEqual({ files: { 'n.txt': '1\n' }, conflicts: [] });
  });
  it('yalnız bir tarafın sildiği dosya sonuçta yoktur', () => {
    expect(mergeFiles({ 'a.txt': 'x\n' }, {}, { 'a.txt': 'x\n' })).toEqual({ files: {}, conflicts: [] });
  });
  it('iki tarafın da sildiği dosya sonuçta yoktur ve çakışma değildir', () => {
    expect(mergeFiles({ 'a.txt': 'x\n' }, {}, {})).toEqual({ files: {}, conflicts: [] });
  });
  it('bir taraf sildi öbürü değiştirdiyse değişen içerik kalır ve yol conflicts listesine girer', () => {
    expect(mergeFiles({ 'a.txt': 'x\n' }, {}, { 'a.txt': 'y\n' })).toEqual({ files: { 'a.txt': 'y\n' }, conflicts: ['a.txt'] });
  });
  it('iki tarafın farklı içerikle eklediği dosyada base boş sayılır, işaretler yazılır ve yol conflicts listesine girer', () => {
    expect(mergeFiles({}, { 'a.txt': '1\n' }, { 'a.txt': '2\n' })).toEqual({
      files: { 'a.txt': '<<<<<<< ours\n1\n=======\n2\n>>>>>>> theirs\n' },
      conflicts: ['a.txt'],
    });
  });
  it('iki tarafın aynı içerikle eklediği dosya çakışmaz', () => {
    expect(mergeFiles({}, { 'a.txt': '1\n' }, { 'a.txt': '1\n' })).toEqual({ files: { 'a.txt': '1\n' }, conflicts: [] });
  });
  it('iki tarafta değişen dosyada mergeText kullanılır ve çakışmayan değişiklikler birleşir', () => {
    const base = { 'a.txt': 'a\nb\nc\n' };
    expect(mergeFiles(base, { 'a.txt': 'A\nb\nc\n' }, { 'a.txt': 'a\nb\nC\n' })).toEqual({
      files: { 'a.txt': 'A\nb\nC\n' },
      conflicts: [],
    });
  });
  it('çakışan dosya yolları artan sıralı listelenir', () => {
    const r = mergeFiles({}, { 'z.txt': '1\n', 'b.txt': '1\n' }, { 'z.txt': '2\n', 'b.txt': '2\n' });
    expect(r.conflicts).toEqual(['b.txt', 'z.txt']);
  });
});

describe('History', () => {
  it('add edilen commit get ile aynen alınır', () => {
    const h = new History();
    const c = mk('c1', [], 1, { 'a.txt': 'b1' });
    h.add(c);
    expect(h.get('c1')).toEqual(c);
  });
  it('bilinmeyen kimlik için get NotFoundError fırlatır', () => {
    expect(() => new History().get('yok')).toThrow(NotFoundError);
  });
  it('bilinmeyen ebeveynli commit eklenirse NotFoundError fırlatır', () => {
    const h = new History();
    expect(() => h.add(mk('c2', ['yok'], 2))).toThrow(NotFoundError);
  });
  it('var olan kimlikle add Error fırlatır', () => {
    const h = new History();
    h.add(mk('c1', [], 1));
    expect(() => h.add(mk('c1', [], 5))).toThrow(Error);
  });
  it('ancestors kendisini ve bütün atalarını çocuktan önce gelecek şekilde verir', () => {
    expect(diamond().ancestors('m')).toEqual(['m', 'a', 'b', 'r']);
  });
  it('ancestors seçim varken zamanı büyük olanı, eşit zamanda kimliği küçük olanı önce verir', () => {
    const h = new History();
    h.add(mk('r', [], 1));
    h.add(mk('y', ['r'], 5));
    h.add(mk('x', ['r'], 5));
    h.add(mk('m', ['y', 'x'], 10));
    expect(h.ancestors('m')).toEqual(['m', 'x', 'y', 'r']);
  });
  it('isAncestor kendisi için true, ilişkisiz commit için false döner', () => {
    const h = diamond();
    expect(h.isAncestor('m', 'm')).toBe(true);
    expect(h.isAncestor('z', 'm')).toBe(false);
  });
  it('isAncestor atayı torun için true, tersini false döndürür', () => {
    const h = diamond();
    expect(h.isAncestor('r', 'm')).toBe(true);
    expect(h.isAncestor('m', 'r')).toBe(false);
  });
  it('mergeBases başka bir ortak atanın atası olan ortak ataları dışarıda bırakır', () => {
    const h = new History();
    h.add(mk('c', [], 1));
    h.add(mk('x', ['c'], 2));
    h.add(mk('m1', ['x'], 3));
    h.add(mk('m2', ['x', 'c'], 4));
    expect(h.mergeBases('m1', 'm2')).toEqual(['x']);
  });
  it('mergeBases iki ortak kökü artan sırada döndürür', () => {
    const h = new History();
    h.add(mk('p', [], 1));
    h.add(mk('q', [], 1));
    h.add(mk('m1', ['p', 'q'], 2));
    h.add(mk('m2', ['q', 'p'], 3));
    expect(h.mergeBases('m1', 'm2')).toEqual(['p', 'q']);
  });
  it('History dışarıdan verilen commit nesnesi değişince saklanan commit değişmez', () => {
    const h = new History();
    const c = mk('c1', [], 1, { 'a.txt': '1' });
    h.add(c);
    c.files['a.txt'] = '2';
    c.parents.push('zz');
    const stored = h.get('c1');
    expect(stored.files).toEqual({ 'a.txt': '1' });
    expect(stored.parents).toEqual([]);
  });
});

describe('Repository', () => {
  it('yeni depo main dalında ve commit yokken başlar', () => {
    const r = new Repository();
    expect(r.current()).toBe('main');
    expect(r.head()).toBeNull();
  });
  it('write ile yazılan dosya read ile okunur ve list yolları artan sırada verir', () => {
    const r = new Repository();
    r.write('b.txt', '1');
    r.write('A.txt', '2');
    r.write('a/x.txt', '3');
    expect(r.list()).toEqual(['A.txt', 'a/x.txt', 'b.txt']);
    expect(r.read('a/x.txt')).toBe('3');
  });
  it('olmayan dosyayı okumak ya da silmek NotFoundError fırlatır', () => {
    const r = new Repository();
    expect(() => r.read('yok.txt')).toThrow(NotFoundError);
    expect(() => r.remove('yok.txt')).toThrow(NotFoundError);
  });
  it('geçersiz yollar write, read ve remove için RepoError fırlatır', () => {
    const r = new Repository();
    const bad = ['', '/a', 'a/', 'a//b', 'a/./b', 'a/../b', '.', '..'];
    for (const p of bad) {
      expect(() => r.write(p, 'x')).toThrow(RepoError);
      expect(() => r.read(p)).toThrow(RepoError);
      expect(() => r.remove(p)).toThrow(RepoError);
    }
  });
  it('commit öncesi status bütün dosyaları added olarak listeler', () => {
    const r = new Repository();
    r.write('b.txt', '1');
    r.write('a.txt', '1');
    expect(r.status()).toEqual({ added: ['a.txt', 'b.txt'], modified: [], deleted: [] });
  });
  it('commit sonrası status değişen, eklenen ve silinen yolları sıralı verir', () => {
    const r = new Repository();
    r.write('a.txt', 'a1');
    r.write('b.txt', 'b1');
    r.commit('one', 'ali', 1);
    r.write('a.txt', 'a2');
    r.remove('b.txt');
    r.write('z.txt', 'z');
    r.write('c.txt', 'c');
    expect(r.status()).toEqual({ added: ['c.txt', 'z.txt'], modified: ['a.txt'], deleted: ['b.txt'] });
  });
  it('commit kimlik döndürür ve head o kimliği gösterir', () => {
    const r = new Repository();
    r.write('a.txt', '1');
    const id = r.commit('one', 'ali', 1);
    expect(id.length).toBeGreaterThan(0);
    expect(r.head()).toBe(id);
  });
  it('değişiklik yokken commit RepoError fırlatır', () => {
    const r = new Repository();
    expect(() => r.commit('m', 'ali', 1)).toThrow(RepoError);
    r.write('a.txt', '1');
    r.commit('one', 'ali', 2);
    expect(() => r.commit('two', 'ali', 3)).toThrow(RepoError);
  });
  it('boş ya da yalnız boşluktan oluşan mesajla commit RepoError fırlatır', () => {
    const r = new Repository();
    r.write('x.txt', '1');
    for (const msg of ['', '   ', '\t']) {
      expect(() => r.commit(msg, 'ali', 1)).toThrow(RepoError);
    }
  });
  it('log geçerli commit ve atalarını yeniden yeniye commit sırasıyla döndürür', () => {
    const r = new Repository();
    r.write('a.txt', '1');
    r.commit('m1', 'ali', 1);
    r.write('a.txt', '2');
    r.commit('m2', 'ali', 2);
    r.write('a.txt', '3');
    r.commit('m3', 'ali', 3);
    expect(r.log().map((c) => c.message)).toEqual(['m3', 'm2', 'm1']);
  });
  it('branch geçerli committe yeni dal açar ve branches sıralı döner', () => {
    const { r, c1 } = baseRepo();
    r.branch('feat');
    expect(r.branches()).toEqual(['feat', 'main']);
    r.checkout('feat');
    expect(r.current()).toBe('feat');
    expect(r.head()).toBe(c1);
  });
  it('branch geçersiz ya da var olan ad için RepoError fırlatır', () => {
    const { r } = baseRepo();
    for (const name of ['Main', 'a_b', '', 'x y', 'a.b']) {
      expect(() => r.branch(name)).toThrow(RepoError);
    }
    expect(() => r.branch('main')).toThrow(RepoError);
    r.branch('feat');
    expect(() => r.branch('feat')).toThrow(RepoError);
  });
  it('branch adı yalnız küçük harf, rakam ve tireden oluşur; 0 ve a-1 kabul edilir', () => {
    const { r } = baseRepo();
    r.branch('0');
    r.branch('a-1');
    expect(r.branches()).toEqual(['0', 'a-1', 'main']);
  });
  it('commit yokken branch RepoError fırlatır', () => {
    const r = new Repository();
    expect(() => r.branch('feat')).toThrow(RepoError);
  });
  it('checkout dalı değiştirir ve çalışma alanını o commit e getirir', () => {
    const { r } = baseRepo();
    r.branch('feat');
    r.checkout('feat');
    r.write('a.txt', 'changed\n');
    r.commit('feat change', 'ali', 2);
    r.checkout('main');
    expect(r.read('a.txt')).toBe('a\nb\nc\n');
    expect(r.head()).not.toBeNull();
    r.checkout('feat');
    expect(r.read('a.txt')).toBe('changed\n');
  });
  it('checkout bilinmeyen dal için NotFoundError fırlatır', () => {
    const { r } = baseRepo();
    expect(() => r.checkout('yok')).toThrow(NotFoundError);
  });
  it('checkout kaydedilmemiş değişiklik varken RepoError fırlatır', () => {
    const { r } = baseRepo();
    r.branch('feat');
    r.write('a.txt', 'dirty\n');
    expect(() => r.checkout('feat')).toThrow(RepoError);
  });
  it('merge kaydedilmemiş değişiklik varken RepoError fırlatır', () => {
    const { r } = baseRepo();
    r.branch('feat');
    r.write('a.txt', 'dirty\n');
    expect(() => r.merge('feat', 'ali', 2)).toThrow(RepoError);
  });
  it('commit yokken merge RepoError fırlatır', () => {
    const r = new Repository();
    expect(() => r.merge('main', 'ali', 1)).toThrow(RepoError);
  });
  it('karşı dal bizim atamızsa merge up-to-date döner ve dal değişmez', () => {
    const { r } = baseRepo();
    r.branch('feat');
    r.write('a.txt', 'a\nb\nC\n');
    const c2 = r.commit('main2', 'ali', 2);
    const res = r.merge('feat', 'ali', 3);
    expect(res.kind).toBe('up-to-date');
    expect(r.head()).toBe(c2);
  });
  it('biz karşı dalın atasıysak merge fast-forward yapar ve dalı ilerletir', () => {
    const { r } = baseRepo();
    r.branch('feat');
    r.checkout('feat');
    r.write('a.txt', 'x\n');
    const c2 = r.commit('feat2', 'ali', 2);
    r.checkout('main');
    const res = r.merge('feat', 'ali', 3);
    expect(res.kind).toBe('fast-forward');
    expect(r.head()).toBe(c2);
    expect(r.read('a.txt')).toBe('x\n');
  });
  it('ayrılmış dallar çakışmazsa iki ebeveynli Merge dal commit atılır', () => {
    const { r } = baseRepo();
    r.branch('feat');
    r.checkout('feat');
    r.write('a.txt', 'A\nb\nc\n');
    r.commit('feat', 'ali', 2);
    r.checkout('main');
    r.write('a.txt', 'a\nb\nC\n');
    const mainId = r.commit('main', 'ali', 3);
    const res = r.merge('feat', 'ali', 4);
    expect(res).toEqual({ kind: 'merged', conflicts: [] });
    expect(r.read('a.txt')).toBe('A\nb\nC\n');
    const top = r.log()[0];
    expect(top.message).toBe('Merge feat');
    expect(top.parents.length).toBe(2);
    expect(top.parents[0]).toBe(mainId);
  });
  it('çakışma varsa commit atılmaz, işaretli dosya yazılır ve birleştirme sürer', () => {
    const { r, mainId } = conflictRepo();
    const res = r.merge('feat', 'ali', 4);
    expect(res.kind).toBe('conflict');
    expect(res.conflicts).toEqual(['a.txt']);
    expect(r.read('a.txt')).toBe('a\n<<<<<<< ours\nO\n=======\nT\n>>>>>>> theirs\nc\n');
    expect(r.head()).toBe(mainId);
  });
  it('birleştirme sürerken checkout ve merge RepoError fırlatır', () => {
    const { r } = conflictRepo();
    r.merge('feat', 'ali', 4);
    expect(() => r.checkout('feat')).toThrow(RepoError);
    expect(() => r.merge('feat', 'ali', 5)).toThrow(RepoError);
  });
  it('çakışmalı birleştirme işaretlerle birlikte commit ile iki ebeveynle biter', () => {
    const { r } = conflictRepo();
    r.merge('feat', 'ali', 4);
    const id = r.commit('fix', 'ali', 5);
    expect(r.log()[0].id).toBe(id);
    expect(r.log()[0].parents.length).toBe(2);
  });
  it('çakışma çözülüp dosya son commit ile aynı olunca commit yine birleştirmeyi bitirir', () => {
    const { r } = conflictRepo();
    r.merge('feat', 'ali', 4);
    r.write('a.txt', 'a\nO\nc\n');
    const id = r.commit('resolved', 'ali', 5);
    expect(r.log()[0].id).toBe(id);
    expect(r.log()[0].parents.length).toBe(2);
  });
  it('abortMerge çalışma alanını birleştirmeden önceki haline döndürür', () => {
    const { r } = conflictRepo();
    r.merge('feat', 'ali', 4);
    r.abortMerge();
    expect(r.read('a.txt')).toBe('a\nO\nc\n');
    expect(() => r.commit('after', 'ali', 5)).toThrow(RepoError);
  });
  it('birleştirme yokken abortMerge RepoError fırlatır', () => {
    const r = new Repository();
    expect(() => r.abortMerge()).toThrow(RepoError);
  });
  it('show commit teki dosya içeriğini verir; bilinmeyen commit ya da dosya NotFoundError fırlatır', () => {
    const r = new Repository();
    r.write('a.txt', 'v1');
    const c1 = r.commit('one', 'ali', 1);
    r.write('a.txt', 'v2');
    const c2 = r.commit('two', 'ali', 2);
    expect(r.show(c1, 'a.txt')).toBe('v1');
    expect(r.show(c2, 'a.txt')).toBe('v2');
    expect(() => r.show('yok', 'a.txt')).toThrow(NotFoundError);
    expect(() => r.show(c1, 'b.txt')).toThrow(NotFoundError);
  });
  it('revert değişikliği geri alır ve Revert kimlik mesajlı commit atar', () => {
    const r = new Repository();
    r.write('a.txt', '1');
    const c1 = r.commit('one', 'ali', 1);
    r.write('a.txt', '2');
    const c2 = r.commit('two', 'ali', 2);
    const res = r.revert(c2, 'ali', 3);
    expect(res).toEqual({ kind: 'reverted', conflicts: [] });
    expect(r.read('a.txt')).toBe('1');
    expect(r.log()[0].message).toBe('Revert ' + c2);
    expect(r.log()[1].id).toBe(c2);
  });
  it('revert çakışırsa hiçbir şey değişmez ve conflict döner', () => {
    const r = new Repository();
    r.write('a.txt', 'x\n');
    r.commit('one', 'ali', 1);
    r.write('a.txt', 'y\n');
    const c2 = r.commit('two', 'ali', 2);
    r.write('a.txt', 'z\n');
    const c3 = r.commit('three', 'ali', 3);
    const res = r.revert(c2, 'ali', 4);
    expect(res.kind).toBe('conflict');
    expect(res.conflicts).toEqual(['a.txt']);
    expect(r.read('a.txt')).toBe('z\n');
    expect(r.head()).toBe(c3);
  });
  it('revert iki ebeveynli commit için RepoError fırlatır', () => {
    const { r } = baseRepo();
    r.branch('feat');
    r.checkout('feat');
    r.write('a.txt', 'A\nb\nc\n');
    r.commit('feat', 'ali', 2);
    r.checkout('main');
    r.write('a.txt', 'a\nb\nC\n');
    r.commit('main', 'ali', 3);
    r.merge('feat', 'ali', 4);
    const m = r.head();
    expect(m).not.toBeNull();
    expect(() => r.revert(m as string, 'ali', 5)).toThrow(RepoError);
  });
  it('revert kaydedilmemiş değişiklik varken RepoError fırlatır', () => {
    const { r, c1 } = baseRepo();
    r.write('a.txt', 'dirty\n');
    expect(() => r.revert(c1, 'ali', 2)).toThrow(RepoError);
  });
  it('revert sonucu mevcut commit ile aynıysa RepoError fırlatır', () => {
    const r = new Repository();
    r.write('a.txt', '1');
    const c1 = r.commit('one', 'ali', 1);
    r.write('a.txt', '2');
    const c2 = r.commit('two', 'ali', 2);
    r.write('a.txt', '1');
    r.commit('three', 'ali', 3);
    expect(c1).not.toBe(c2);
    expect(() => r.revert(c2, 'ali', 4)).toThrow(RepoError);
  });
  it('ilk commit geri alınınca ebeveyn boş dosya kümesi sayılır ve depo boş kalır', () => {
    const r = new Repository();
    r.write('a.txt', '1');
    const c1 = r.commit('one', 'ali', 1);
    const res = r.revert(c1, 'ali', 2);
    expect(res).toEqual({ kind: 'reverted', conflicts: [] });
    expect(r.list()).toEqual([]);
    expect(r.head()).not.toBe(c1);
  });
  it('5000 commitlik geçmişte log yığın taşması olmadan tüm atalarını verir', () => {
    const r = new Repository();
    for (let i = 0; i < 5000; i++) {
      r.write('n.txt', String(i));
      r.commit('c' + i, 'ali', i);
    }
    const log = r.log();
    expect(log.length).toBe(5000);
    expect(log[0].message).toBe('c4999');
    expect(log[4999].message).toBe('c0');
  });
});
