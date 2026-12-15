# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_feature.test.ts`, the acceptance suite the task owner approved before any code was written (ts5d698dd52afd).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 13 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| topoSort > aynı anda hazır düğümlerde alfabetik olarak en küçük önce gelir: {c:[], a:[], b:[]} sonucu [a, b, c] | passed |
| topoSort > aynı girdi her çağrıda aynı sonucu verir | passed |
| topoSort > bağımlılık hazır olduktan sonra alfabetik sırada yerini alır: {b:[z], a:[]} sonucu [a, z, b] | passed |
| topoSort > boş bağımlılık nesnesi boş dizi döndürür | passed |
| topoSort > döngü RangeError fırlatır: {a:[b], b:[a]} | passed |
| topoSort > döngünün hata mesajı cycle kelimesini içerir | passed |
| topoSort > elmas bağımlılıkta her düğüm tüm bağımlılıklarından sonra gelir | passed |
| topoSort > girdi nesnesi sıralamadan sonra değişmez | passed |
| topoSort > her düğüm sonuçta tam bir kez yer alır (anahtarlar ve listedeki düğümler) | passed |
| topoSort > kendine bağımlı düğüm RangeError fırlatır: {a:[a]} | passed |
| topoSort > uzun döngü (a, b, c) yanında asiklik düğümler olsa da RangeError fırlatır | passed |
| topoSort > yalnızca bağımlılık listelerinde geçen düğüm de sonuca bir kez eklenir: {a:[x]} sonucu [x, a] | passed |
| topoSort > zincirde her düğüm bağımlılığından sonra gelir: {b:[a], c:[b]} sonucu [a, b, c] | passed |
