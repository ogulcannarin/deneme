# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `vote_api.test.ts`, the acceptance suite the task owner approved before any code was written (tsc1f2af5ec3ce).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 61 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| VoteService > NotFoundError sınıfı Error sınıfından türetilmiştir | passed |
| VoteService > aynı seçmen farklı bir ankette oy verebilir | passed |
| VoteService > close anketi kapatır ve isOpen false döndürür | passed |
| VoteService > close olmayan anket için NotFoundError fırlatır | passed |
| VoteService > create 2 seçenekten az seçenekle RangeError fırlatır | passed |
| VoteService > create boş veya boşluktan oluşan seçeneği RangeError ile reddeder | passed |
| VoteService > create boş veya boşluktan oluşan soruyu RangeError ile reddeder | passed |
| VoteService > create ilk anketin kimliğini 1 yapar ve sonraki anketlere 2, 3 diye artan kimlik verir | passed |
| VoteService > create tam 2 seçenekle anket oluşturur | passed |
| VoteService > create tekrar eden seçenekleri RangeError ile reddeder | passed |
| VoteService > isOpen yeni oluşturulan anket için true döndürür | passed |
| VoteService > kapalı bir anketi tekrar kapatmak hata fırlatmaz | passed |
| VoteService > question oluşturulurken verilen soru metnini döndürür | passed |
| VoteService > results olmayan anket için NotFoundError fırlatır | passed |
| VoteService > results oy almayan seçenekleri 0 olarak listeler | passed |
| VoteService > vote anketin seçeneği olmayan bir seçenek için RangeError fırlatır | passed |
| VoteService > vote aynı seçmen aynı seçeneğe yeniden oy verirse sayım değişmez | passed |
| VoteService > vote aynı seçmen farklı bir seçeneğe yeniden oy verirse hata fırlatmaz, eski oyu geri alır ve yeni seçeneğ | passed |
| VoteService > vote aynı seçmen oyunu değiştirdikten sonra tekrar değiştirebilir | passed |
| VoteService > vote bir seçmenin oy değişikliği diğer seçmenlerin oylarını etkilemez | passed |
| VoteService > vote boş veya boşluktan oluşan seçmen adıyla RangeError fırlatır | passed |
| VoteService > vote ilk oyda true, aynı seçmenin sonraki oyunda false döndürür | passed |
| VoteService > vote kapalı anket: oy değiştirme RangeError fırlatır ve sayım değişmez | passed |
| VoteService > vote kapalı bir ankete RangeError fırlatır | passed |
| VoteService > vote olmayan anket için NotFoundError fırlatır | passed |
| VoteService > vote oy değiştirirken bilinmeyen seçenek RangeError fırlatır ve eski oy korunur | passed |
| VoteService > vote oyu kaydeder ve results o seçeneğin sayısını artırır | passed |
| VoteService > winner en yüksek oyda eşitlik varsa null döndürür | passed |
| VoteService > winner en çok oy alan seçeneği döndürür | passed |
| VoteService > winner hiç oy yoksa null döndürür | passed |
| bitiş zamanı > POST /polls endsAt ISO metniyle 201 döndürür ve bitiş anından sonra GET open false gösterir | passed |
| bitiş zamanı > POST /polls endsAt verilmezse anket bitiş zamanı olmadan açık kalır | passed |
| bitiş zamanı > bitiş zamanı geçtikten sonra isOpen false döndürür | passed |
| bitiş zamanı > bitiş zamanı geçtikten sonra oy RangeError poll is closed ile reddedilir ve sayım değişmez | passed |
| bitiş zamanı > bitiş zamanı olan anketler de ardışık kimlik almaya devam eder | passed |
| bitiş zamanı > bitiş zamanı verilen anket bitiş anından önce açık kalır ve bitiş anında kapanır | passed |
| bitiş zamanı > bitiş zamanı verilmeyen anket çok sonra bile açık kalır ve oy kabul eder | passed |
| bitiş zamanı > bitiş zamanından önce elle kapatılan anket bitiş zamanı geçince de kapalı kalır | passed |
| bitiş zamanı > bitiş zamanından önce verilen oy kabul edilir | passed |
| bitiş zamanı > endsAt ile oluşan anket bitiş anından sonra oy verilince 409 döner ve sayım değişmez | passed |
| handle > GET /polls/<id> 200 ile { question, open, results } döndürür | passed |
| handle > GET /polls/<id> olmayan anket için 404 döndürür | passed |
| handle > POST /polls eksik alan içeren veriyle 400 döndürür | passed |
| handle > POST /polls geçerli veriyle 201 ve { id } döndürür | passed |
| handle > POST /polls geçersiz anket verisiyle 400 döndürür ve anket oluşturmaz | passed |
| handle > POST /polls yanlış tipte alan içeren veriyle 400 döndürür | passed |
| handle > POST /polls/<id>/close 200 ve { winner } döndürür, oy yoksa winner null | passed |
| handle > POST /polls/<id>/close en çok oy alan seçeneği winner olarak döndürür | passed |
| handle > POST /polls/<id>/close olmayan anket için 404 döndürür | passed |
| handle > POST /polls/<id>/close sonrası oy verme 409 ile reddedilir | passed |
| handle > POST /polls/<id>/votes aynı seçeneğe yeniden oy verirse 200 ve değişmeyen { results } döndürür | passed |
| handle > POST /polls/<id>/votes eksik veya yanlış tipte alanla 409 döndürür | passed |
| handle > POST /polls/<id>/votes geçerli oyda 201 ve güncel { results } döndürür | passed |
| handle > POST /polls/<id>/votes geçersiz oyda 409 döndürür | passed |
| handle > POST /polls/<id>/votes ilk oyda 201 döndürür, oy değişikliğinde 200 döndürür | passed |
| handle > POST /polls/<id>/votes kapalı anket için oy değişikliği 409 döndürür ve sayım değişmez | passed |
| handle > POST /polls/<id>/votes olmayan anket için 404 döndürür | passed |
| handle > POST /polls/<id>/votes oy değişikliğinde 200 ve güncel { results } döndürür | passed |
| handle > POST /polls/<id>/votes oy değişikliğinde bilinmeyen seçenek 409 döndürür ve eski oy korunur | passed |
| handle > bilinmeyen yöntem, yol veya sayısal olmayan kimlik 404 döndürür | passed |
| handle > her hata yanıtının gövdesi yalnızca error metin alanı içerir | passed |
