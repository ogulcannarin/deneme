# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `campaign.test.ts`, the acceptance suite the task owner approved before any code was written (ts9b9c55b39d34).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 24 passed, 0 failed.
- Reviewer verdict: approved.
- Real services: postgres, started fresh for every test run on a private network. To run the tests yourself, start them and set DATABASE_URL (see sandbox_services.ts).

| Test | Result |
|---|---|
| kampanya oluşturma ve bilgi > createCampaign yeni kampanyanın kimliğini sayı olarak döndürür ve kampanya açık başlar | passed |
| kampanya oluşturma ve bilgi > getCampaign stok ve minimum katılımcı sayısını oluşturulduğu gibi saklar | passed |
| katılım > aynı kullanıcının eşzamanlı iki çekilmesinden yalnız biri true döner | passed |
| katılım > eşzamanlı 10 katılımdan stok 3 iken tam 3 tanesi joined olur, katılımcı sayısı stoğu aşmaz | passed |
| katılım > eşzamanlı katılım ve çekilmeler birbirini bozmaz: sonuçlar ve katılımcı listesi tutarlı kalır | passed |
| katılım > ilk katılım joined döndürür ve katılımcıyı listeye ekler | passed |
| katılım > minimuma ulaşıldıktan sonra da stok doluncaya kadar katılım kabul edilir | passed |
| katılım > stok 1 iken ikinci katılım sold_out döner (stok sınırının kendisi kabul edilir) | passed |
| katılım > stok kadar katılım kabul edilir, stok dolunca yeni katılım sold_out döner ve listeye eklenmez | passed |
| katılım > süre dolduktan sonra katılım closed döner ve katılımcı eklenmez | passed |
| minimum, indirim ve settle > indirimli fiyat birim fiyat * (1 - indirim yüzdesi / 100) ile hesaplanır | passed |
| minimum, indirim ve settle > minimum sayıya ulaşılınca süre dolduktan sonra settle discount_active döner ve tüm katılımc | passed |
| minimum, indirim ve settle > minimum tam sayıda katılımcıyla indirim aktif olur; bir eksikle olmaz | passed |
| minimum, indirim ve settle > settle çağrılmadan süre dolsa bile kampanya kendiliğinden kapanmaz | passed |
| minimum, indirim ve settle > süre dolduktan sonra settle tekrar çağrılınca ilk sonuçla aynı sonucu döner | passed |
| minimum, indirim ve settle > süre dolmadan minimum sağlansa bile settle open döner | passed |
| minimum, indirim ve settle > süre dolmadan settle open döner, fiyat null ve hiçbir iade yazılmaz | passed |
| süre sonu iade > süre dolup minimum sağlanmazsa settle refunded döner, fiyat null ve kalan her katılımcı refunded olur | passed |
| süre sonu iade > çekilme sonrası kalan katılımcı sayısı minimumun altındaysa iade yapılır, ilk anda minimum sağlanmış ol | passed |
| süre sonu iade > çekilmeye rağmen kalan katılımcı sayısı minimuma eşit veya üstündeyse indirim aktif olur | passed |
| vazgeçme > kampanyada olmayan kullanıcının çekilmesi false döner ve listeyi değiştirmez | passed |
| vazgeçme > minimuma ulaşılıp indirim geçerli olduktan sonra da çekilme kabul edilir | passed |
| vazgeçme > süre dolduktan sonra çekilme false döner ve katılımcı listede kalır | passed |
| vazgeçme > süre dolmadan katılımcı çekilebilir: withdraw true döner ve katılımcı listeden çıkar | passed |
