# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `glob_match_acceptance_test.go`, the acceptance suite the task owner approved before any code was written (ts6f42e6cac704).
- Run: the pinned Go sandbox image; the result is bound to a signed receipt.
- Result: 57 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| TestExpand > Birden cok sureli grup soldan saga acilir | passed |
| TestExpand > Bos secenek acilir | passed |
| TestExpand > Bos sureli parantez tek bos secenek olarak acilir | passed |
| TestExpand > Expand dogrudan cagrildiginda kapanmayan sureli parantez icin ErrPattern dondurur | passed |
| TestExpand > Expand dogrudan cagrildiginda sureli parantezleri soldan saga ve ic ice acar | passed |
| TestExpand > Gecersiz desen Expand ile ErrPattern dondurur | passed |
| TestExpand > Kacis isaretleri acilimda korunur | passed |
| TestExpand > Kose parantez kumesi acilimda degismeden kalir | passed |
| TestExpand > Sureli parantezler soldan saga ve ic ice acilir | passed |
| TestExpand > Sureli parantezsiz desen kendisini tek oge olarak dondurur | passed |
| TestExpand > Yinelenen acilimlar sirayla korunur | passed |
| TestMatch > Aralik ve rakam kumesinin sinir karakterleri dogru eslesir | passed |
| TestMatch > Bastaki cift yildiz sifir veya daha cok bolumle eslesir | passed |
| TestMatch > Bolum icindeki cift yildiz iki yildiz gibi davranir | passed |
| TestMatch > Bos kume ErrPattern dondurur | passed |
| TestMatch > Bos secenek kabul edilir | passed |
| TestMatch > Bos sureli parantez tek bos secenek olarak eslesir | passed |
| TestMatch > Desen yolun tamamina uymalidir, yalnizca bir parcasina degil | passed |
| TestMatch > Eslesme buyuk kucuk harf ayrimina duyarlidir | passed |
| TestMatch > Eslesmeyen gecerli desen hatasiz false doner | passed |
| TestMatch > Gecersiz desen yol uymasa bile ErrPattern dondurur | passed |
| TestMatch > Joker icermeyen desen yalnizca birebir ayni yolla eslesir | passed |
| TestMatch > Kacis isareti sureli parantez icinde de gecerlidir | passed |
| TestMatch > Kapanmayan kose parantez ErrPattern dondurur | passed |
| TestMatch > Kapanmayan sureli parantez ErrPattern dondurur | passed |
| TestMatch > Kose parantez kumedeki tek karakterle eslesir | passed |
| TestMatch > Match dogrudan cagrildiginda kapanmayan kose parantez icin ErrPattern dondurur | passed |
| TestMatch > Match dogrudan cagrildiginda tek basina cift yildizli desen tam yolu eslestirir | passed |
| TestMatch > Olumlu kume egik cizgi iceriyorsa egik cizgiyle eslesir | passed |
| TestMatch > Olumsuz kume egik cizgiyle eslesmez | passed |
| TestMatch > Olumsuz kume kumede olmayan bir karakterle eslesir | passed |
| TestMatch > Sondaki cift yildiz sifir bolumle de eslesir | passed |
| TestMatch > Sondaki tek ters egik cizgi ErrPattern dondurur | passed |
| TestMatch > Soru isareti bayt degil Unicode karakteriyle eslesir | passed |
| TestMatch > Soru isareti bolum sinirini gecemez | passed |
| TestMatch > Soru isareti tam bir karakterle eslesir | passed |
| TestMatch > Sureli parantez disindaki kapanis parantezi ve virgul siradan karakterdir | passed |
| TestMatch > Sureli parantez seceneklerden biriyle eslesir | passed |
| TestMatch > Sureli parantez secenekleri egik cizgi iceribilir | passed |
| TestMatch > Sureli parantezler ic ice olabilir | passed |
| TestMatch > Tek basina cift yildiz sifir veya daha cok bolumle eslesir | passed |
| TestMatch > Tek karakterli aralik gecerlidir | passed |
| TestMatch > Ters aralik ErrPattern dondurur | passed |
| TestMatch > Ters egik cizgi sonraki karakteri siradan karakter yapar | passed |
| TestMatch > Yalniz cift yildiz her yolla eslesir | passed |
| TestMatch > Yildiz bir bolum icinde sifir karakterle eslesir | passed |
| TestMatch > Yildiz bolum icinde birden cok karakteri yakalar | passed |
| TestMatch > Yildiz bolum sinirini gecemez | passed |
| TestSelect > Ayni yol iki kez secilirse sonucta iki kez bulunur | passed |
| TestSelect > Gecersiz desen nil ve ErrPattern dondurur | passed |
| TestSelect > Her yol icin son uyan desen belirleyicidir | passed |
| TestSelect > Hic yol verilmezse sonuc bostur | passed |
| TestSelect > Hicbir desenle uymayan yol secilmez | passed |
| TestSelect > Hicbir yol secilmediginde sonuc bostur | passed |
| TestSelect > Olumsuz desen onceki secimleri kaldirir | passed |
| TestSelect > Ornekteki desenler beklenen yollari secer | passed |
| TestSelect > Sonuc yollarini paths sirasinda dondurur | passed |
