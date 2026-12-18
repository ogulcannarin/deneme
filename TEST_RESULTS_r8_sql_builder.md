# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `r8_sql_builder.test.ts`, the acceptance suite the task owner approved before any code was written (ts45b1f9ed6401).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 13 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| buildInsert > buildInsert("users", { name: "a", age: 3 }) tam olarak { text: 'INSERT INTO "users" ("name", "age") VALUES | passed |
| buildInsert > değerler metne hiç yazılmaz, yalnız values dizisinde döner | passed |
| buildInsert > dönen nesne yalnız text ve values anahtarlarını içerir | passed |
| buildInsert > her sütun adı çift tırnak içine alınır | passed |
| buildInsert > null, 0 ve false değerleri olduğu gibi values dizisinde kalır | passed |
| buildInsert > parametreler $1 den başlayarak beş sütun için $1..$5 olarak numaralanır | passed |
| buildInsert > sütun adı içindeki çift tırnak ikilenir | passed |
| buildInsert > sütunlar nesnenin anahtar sırasıyla yazılır ve values aynı sırada döner | passed |
| buildInsert > sütunu olmayan satır (boş nesne) için Error fırlatılır | passed |
| buildInsert > tablo adı içindeki çift tırnak ikilenir | passed |
| buildInsert > tablo adı çift tırnak içine alınır | passed |
| buildInsert > tek sütunlu satır için metin ve values doğru üretilir | passed |
| buildInsert > values dizisinin uzunluğu sütun sayısına eşittir | passed |
