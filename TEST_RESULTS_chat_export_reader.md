# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `chat_export_reader.test.ts`, the acceptance suite the task owner approved before any code was written (ts68e184799c7b).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 16 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| countByAuthor > CRLF satırlı dışa aktarımda sayılar mesaj başına doğrudur | passed |
| countByAuthor > her yazarın gönderdiği mesaj sayısını döndürür | passed |
| countByAuthor > yazarsız zaman damgalı satırlar sayılmaz | passed |
| countByAuthor > çok satırlı mesaj tek mesaj sayılır, devam satırları sayıya eklenmez | passed |
| parseChat > CRLF satır sonlarındaki sondaki  karakteri mesaj metnine girmez | passed |
| parseChat > CRLF satırında time, author ve text alanlarında  kalmaz | passed |
| parseChat > atlanan satırdan sonra gelen başlıksız satır önceki mesaja eklenmez ve atılır | passed |
| parseChat > başlık olmayan devam satırlarını önceki mesaja satır sonlarıyla birleştirir | passed |
| parseChat > devam satırındaki iki nokta başlık sayılmaz, mesaj metnine eklenir | passed |
| parseChat > ilk başlıktan önce gelen devam satırı atılır | passed |
| parseChat > mesajları dışa aktarımdaki sırayla döndürür | passed |
| parseChat > tek bir başlık satırını time, author ve text alanlarına ayırır | passed |
| parseChat > text alanı iki nokta-boşluktan sonraki metindir ve ilk iki nokta yazar adını bitirir | passed |
| parseChat > time alanı satırdaki tarih ve saat yazısını aynen tutar | passed |
| parseChat > yazarsız zaman damgalı satır mesaj üretmez ve atlanır | passed |
| parseChat > çok satırlı mesajın time ve author alanları başlık satırından gelir | passed |
