# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `invoice_numbers.test.ts`, the acceptance suite the task owner approved before any code was written (ts6e11074f5f93).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 46 passed, 0 failed.
- Reviewer verdict: approved.
- Real services: postgres, started fresh for every test run on a private network. To run the tests yourself, start them and set DATABASE_URL (see sandbox_services.ts).

| Test | Result |
|---|---|
| fatura numaralari > Alt sınır seriye ve yıla göredir: başka seri ya da yılda önceki tarih kabul edilir | passed |
| fatura numaralari > Artık yıl günü 2028-02-29 geçerli tarih olarak kabul edilir | passed |
| fatura numaralari > Aynı seri farklı yıllarda bağımsızdır: yeni yıl 000001 ile başlar | passed |
| fatura numaralari > Aynı taslak eş zamanlı iki kez issue edilirse iki çağrı da tek bir numara alır ve sonraki fatura sır | passed |
| fatura numaralari > Bir InvoiceBook tarafından açılan taslak, başka bir InvoiceBook ile kesilebilir | passed |
| fatura numaralari > Farklı InvoiceBook nesnelerinden eş zamanlı issue çağrıları boşluk ya da tekrar üretmez | passed |
| fatura numaralari > Farklı seriler birbirinden bağımsızdır: ikisi de 000001 ile başlar | passed |
| fatura numaralari > Fatura yılı, issue a verilen tarihin yılıdır: 2027-01-02 tarihi SERI-2027-000001 üretir | passed |
| fatura numaralari > Gerçek olmayan tarihler (2026-02-30, 2026-13-01, 2026-00-10, 2025-02-29) RangeError fırlatır | passed |
| fatura numaralari > Geçersiz tarihle yapılan issue RangeError fırlatır, taslak açık kalır ve numara harcanmaz | passed |
| fatura numaralari > Silinmiş (discard edilmiş) taslak için issue UnknownDraft fırlatır | passed |
| fatura numaralari > Son faturadan önceki tarihle yapılan issue RangeError fırlatır ve numara harcamaz | passed |
| fatura numaralari > Sıra her seri ve yıl için 1den başlar ve 1, 2, 3 diye boşluksuz ilerler | passed |
| fatura numaralari > Tarih, aynı seri ve yılın son faturasının tarihinden önceyse RangeError fırlatır | passed |
| fatura numaralari > Tarih, son faturanın tarihine eşitse kabul edilir ve sıra devam eder | passed |
| fatura numaralari > Taslak açmak numara harcamaz: önce açılan taslak sonra kesilirse seri ve yıl için ilk numara 000001  | passed |
| fatura numaralari > UnknownDraft bir Error alt sınıfıdır ve issue hatası olarak fırlatılır | passed |
| fatura numaralari > Var olmayan taslak kimliği ile issue UnknownDraft fırlatır | passed |
| fatura numaralari > YYYY-MM-DD biçimi dışındaki tarihler (26-05-01, 2026-5-1, 2026/05/01) RangeError fırlatır | passed |
| fatura numaralari > Zaten kesilmiş bir taslak için issue aynı numarayı döner ve yeni fatura oluşturmaz | passed |
| fatura numaralari > cancel hiç kesilmemiş bir numara için false döner | passed |
| fatura numaralari > cancel true döner, find faturayı verilen sebeple iptal edilmiş gösterir | passed |
| fatura numaralari > cancel zaten iptal edilmiş bir fatura için false döner | passed |
| fatura numaralari > close çözülür ve aynı veritabanındaki başka açık bir InvoiceBook çalışmaya devam eder | passed |
| fatura numaralari > discard açık bir taslağı siler ve true döner; silinen taslak artık kesilemez | passed |
| fatura numaralari > discard kesilmiş bir faturayı silmez ve false döner | passed |
| fatura numaralari > discard var olmayan bir kimlik için false döner | passed |
| fatura numaralari > draft 1 harfli seriyi RangeError ile reddeder | passed |
| fatura numaralari > draft 2 ve 5 harfli büyük harf seriyi kabul eder | passed |
| fatura numaralari > draft 6 harfli seriyi RangeError ile reddeder | passed |
| fatura numaralari > draft küçük harf içeren ya da rakamlı seriyi RangeError ile reddeder | passed |
| fatura numaralari > draft negatif tutar için RangeError fırlatır | passed |
| fatura numaralari > draft sayısal bir kimlik (number) döner | passed |
| fatura numaralari > draft tam sayı olmayan tutar (10.5) için RangeError fırlatır | passed |
| fatura numaralari > draft tutar 0 için RangeError fırlatır | passed |
| fatura numaralari > draft tutar olarak 1 kuruşu kabul eder | passed |
| fatura numaralari > find kesilmiş faturayı number, customer, amount, date, cancelled=false, reason=null olarak döner | passed |
| fatura numaralari > find var olmayan bir numara için null döner | passed |
| fatura numaralari > init tekrar çağrılabilir ve aynı veritabanına yeni bir InvoiceBook için de hata vermez | passed |
| fatura numaralari > issue numarayı SERI-YIL-SIRA biçiminde, sıra altı haneli döner (örn. AB-2026-000001) | passed |
| fatura numaralari > totals açık taslakları saymaz | passed |
| fatura numaralari > totals bilinmeyen seri ya da yıl için 0, 0, 0 döner | passed |
| fatura numaralari > totals yalnız iptal edilmemiş kesilmiş faturaların sayısını ve kuruş cinsinden tutarını sayar; iptal | passed |
| fatura numaralari > İki InvoiceBook nesnesi aynı DATABASE_URL ile çalışır: biri kestiği faturayı diğeri bulur | passed |
| fatura numaralari > İptal edilen numara yeniden kullanılmaz: sonraki fatura bir sonraki sırayı alır | passed |
| fatura numaralari > İptal edilmiş fatura da son fatura sayılır: alt sınırı onun tarihidir | passed |
