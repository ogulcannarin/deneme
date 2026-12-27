# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `call_matcher.test.ts`, the acceptance suite the task owner approved before any code was written (tsbb49c4bf6512).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 27 passed, 0 failed.
- Reviewer verdict: approved.
- Real services: postgres, started fresh for every test run on a private network. To run the tests yourself, start them and set DATABASE_URL (see sandbox_services.ts).

| Test | Result |
|---|---|
| createCallMatcher ve koordinat doğrulama > acceptTimeoutMs 0, negatif veya NaN ise createCallMatcher TypeError verir | passed |
| createCallMatcher ve koordinat doğrulama > acceptTimeoutMs 1 kabul edilir ve dönen nesne addDriver fonksiyonu içerir | passed |
| createCallMatcher ve koordinat doğrulama > sonlu olmayan sürücü koordinatı (NaN, Infinity) TypeError verir | passed |
| createCallMatcher ve koordinat doğrulama > sürücü boylamı 180 kabul edilir | passed |
| createCallMatcher ve koordinat doğrulama > sürücü boylamı 180.5 veya -180.5 TypeError verir | passed |
| createCallMatcher ve koordinat doğrulama > sürücü enlemi 90 değerinin üstü TypeError verir | passed |
| createCallMatcher ve koordinat doğrulama > sürücü enlemi 90 ve -90 kabul edilir | passed |
| createCallMatcher ve koordinat doğrulama > yolcu koordinatı aralık dışı veya sonlu değilse requestCall TypeError verir | passed |
| kabul süresi > acceptTimeoutMs içinde verilen kabul geçerlidir | passed |
| kabul süresi > kısa bir beklemeden sonra uzun acceptTimeoutMs içinde verilen kabul accepted olur | passed |
| kabul süresi > süre dolmuş ve başka boş sürücü yoksa geç yanıt unmatched döndürür | passed |
| kabul süresi > süre içinde kabul edilmeyen teklif bir sonraki sürücüye geçer | passed |
| yanıt hataları ve kalıcılık > bilinmeyen callId için respond RangeError verir | passed |
| yanıt hataları ve kalıcılık > reddeden sürücünün aynı çağrıya tekrar yanıtı RangeError verir | passed |
| yanıt hataları ve kalıcılık > teklif edilmemiş sürücünün yanıtı RangeError verir | passed |
| yanıt hataları ve kalıcılık > çağrı durumu PostgreSQL de tutulur; yeni bağlantıdaki matcher aynı çağrıyı kabul ettirebil | passed |
| çağrı eşleştirme > aynı anda gelen çağrılarda iki sürücü iki farklı çağrıya verilir, üçüncü unmatched kalır | passed |
| çağrı eşleştirme > aynı anda gelen üç çağrıdan tek boş sürücü yalnız birine verilir | passed |
| çağrı eşleştirme > boş sürücü yoksa requestCall status unmatched ve driverId null döndürür | passed |
| çağrı eşleştirme > en yakın boş sürücü, yolcudan düz (büyük daire) mesafeye göre seçilir | passed |
| çağrı eşleştirme > kabul edilen sürücü markFree çağrılana kadar meşgul kalır, markFree sonrası yeniden teklif alır | passed |
| çağrı eşleştirme > mesafe ham derece farkı değil büyük daire (haversine) mesafesidir | passed |
| çağrı eşleştirme > reddeden sürücüye aynı çağrı geri teklif edilmez; sonraki sürücü yoksa unmatched döner | passed |
| çağrı eşleştirme > requestCall callId metni ve status offered ile teklif edilen sürücüyü döndürür | passed |
| çağrı eşleştirme > sürücü reddederse çağrı bir sonraki en yakın boş sürücüye geçer | passed |
| çağrı eşleştirme > teklif edilen sürücü açık teklif sürerken başka çağrı almaz | passed |
| çağrı eşleştirme > çağrı geçirilirken en yakın boş sürücü o anki duruma göre seçilir | passed |
