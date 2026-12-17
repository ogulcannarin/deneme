# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `survey_api_acceptance_test.go`, the acceptance suite the task owner approved before any code was written (ts32f90f942782).
- Run: the pinned Go sandbox image; the result is bound to a signed receipt.
- Result: 64 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| TestClose > anket yoksa Close ErrSurveyNotFound döndürür | passed |
| TestClose > açık anket Close ile kapanır ve IsOpen false döner | passed |
| TestClose > kapalı anketi yeniden kapatmak nil hata döndürür | passed |
| TestClose > yeni anket IsOpen ile açık görünür | passed |
| TestCreate > boş bir seçenek varsa Create ErrSurveyRule döndürür | passed |
| TestCreate > hiç seçenek verilmezse Create ErrSurveyRule döndürür | passed |
| TestCreate > ilk anket kimliği 1, ikincisi 2 olur ve hata nil döner | passed |
| TestCreate > soru boşsa Create ErrSurveyRule döndürür | passed |
| TestCreate > tek seçenekle Create ErrSurveyRule döndürür | passed |
| TestCreate > tekrar eden seçenek varsa Create ErrSurveyRule döndürür | passed |
| TestCreate > üç farklı seçenekle Create nil hata ve yeni kimlik döndürür | passed |
| TestErrorBodies > tüm hata yanıtlarının gövdesi error metin alanı içerir | passed |
| TestGetSurvey > GET anket yoksa 404 döndürür | passed |
| TestGetSurvey > GET kapalı anket open false döndürür | passed |
| TestGetSurvey > GET survey 200 ile question open ve results döndürür | passed |
| TestPostClose > POST close anket yoksa 404 döndürür | passed |
| TestPostClose > POST close açık anketi 200 ve kazananla kapatır | passed |
| TestPostClose > POST close kapalı anketi yeniden kapatınca 200 döner | passed |
| TestPostClose > POST close oy yoksa winner boş metin olur | passed |
| TestPostSurveys > POST surveys boş bir seçenek içeriyorsa 400 döndürür | passed |
| TestPostSurveys > POST surveys boş soruyla 400 döndürür | passed |
| TestPostSurveys > POST surveys geçerli veriyle 201 ve int tipinde id döndürür | passed |
| TestPostSurveys > POST surveys options alanı eksikse 400 döndürür | passed |
| TestPostSurveys > POST surveys question alanı eksikse 400 döndürür | passed |
| TestPostSurveys > POST surveys tek seçenekle 400 döndürür | passed |
| TestPostSurveys > options metni virgülle bölünür ve boşluklar kırpılır: a, b seçenekleri a ve b olur | passed |
| TestPostVotes > POST votes anket yoksa 404 döndürür | passed |
| TestPostVotes > POST votes anket yoksa ve gövde boşsa yine 404 döndürür | passed |
| TestPostVotes > POST votes aynı seçmen aynı seçenekle yeniden oy verirse 200 ve results değişmez | passed |
| TestPostVotes > POST votes aynı seçmen farklı seçenekle yeniden oy verirse 200 ve güncel results döndürür | passed |
| TestPostVotes > POST votes geçerli oyla 201 ve int tipinde results döndürür | passed |
| TestPostVotes > POST votes geçersiz seçenekle 409 döndürür | passed |
| TestPostVotes > POST votes geçersiz seçenekle yeniden oy verirse 409 döner ve ilk oy sayılmaya devam eder | passed |
| TestPostVotes > POST votes kapalı ankette 409 döndürür | passed |
| TestPostVotes > POST votes option alanı eksikse 409 döndürür | passed |
| TestPostVotes > POST votes voter alanı eksikse 409 döndürür | passed |
| TestQuestion > Question Create ile verilen soru metnini döndürür | passed |
| TestQuestion > anket yoksa IsOpen ErrSurveyNotFound döndürür | passed |
| TestQuestion > anket yoksa Question ErrSurveyNotFound döndürür | passed |
| TestResults > Results her seçeneğin oy sayısını verir | passed |
| TestResults > anket yoksa Results ErrSurveyNotFound döndürür | passed |
| TestResults > yeni anketin Results her seçeneğini 0 ile eşler | passed |
| TestRouting > sayı olmayan id 404 döndürür | passed |
| TestRouting > tanınmayan yol 404 döndürür | passed |
| TestRouting > tanınmayan yöntem 404 döndürür | passed |
| TestVote > anket kapandıktan sonra oy değiştirilemez ve Vote ErrSurveyRule döner | passed |
| TestVote > anket yoksa Vote ErrSurveyNotFound döndürür | passed |
| TestVote > anket yoksa ve seçenek geçersizse Vote yine ErrSurveyNotFound döndürür | passed |
| TestVote > aynı seçmen aynı seçenek için yeniden oy verirse Vote nil döner ve sonuç değişmez | passed |
| TestVote > aynı seçmen farklı bir ankette yeniden oy verebilir | passed |
| TestVote > aynı seçmen üç kez oy verirse yalnızca son seçeneği sayılır | passed |
| TestVote > açık ankette aynı seçmen farklı seçenek için yeniden oy verirse Vote nil döner ve eski oy geri alınır | passed |
| TestVote > açık ankette geçerli seçenek ve yeni seçmen için bir oy sayılır | passed |
| TestVote > farklı iki seçmenin aynı seçenek için oyları ayrı ayrı sayılır | passed |
| TestVote > kapalı ankete oy verilirse Vote ErrSurveyRule döndürür | passed |
| TestVote > seçenek anket içinde yoksa Vote ErrSurveyRule döndürür | passed |
| TestVote > seçmen boşsa Vote ErrSurveyRule döndürür | passed |
| TestVote > yeniden oy verirken boş seçmen ErrSurveyRule döner ve sonuç değişmez | passed |
| TestVote > yeniden oy verirken geçersiz seçenek ErrSurveyRule döner ve ilk oy yerinde kalır | passed |
| TestWinner > anket yoksa Winner ErrSurveyNotFound döndürür | passed |
| TestWinner > en yüksek sayıda eşitlik varsa Winner boş metin ve false döner | passed |
| TestWinner > en çok oy alan seçenek ve true döner | passed |
| TestWinner > eşitlik en yüksek sayının altındaysa kazanan yine döner | passed |
| TestWinner > hiç oy yoksa Winner boş metin ve false döner | passed |
