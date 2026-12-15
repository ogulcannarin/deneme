# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_feature.test.ts`, the acceptance suite the task owner approved before any code was written (ts2e6dd7ffc68a).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 18 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| toCamel > toCamel ardışık alt çizgilerden oluşan boş parçaları atar: make__it -> makeIt | passed |
| toCamel > toCamel birden çok parçayı birleştirir ve sonraki parçaların ilk harfini büyütür: a_b_c -> aBC | passed |
| toCamel > toCamel boş dize için boş dize döndürür | passed |
| toCamel > toCamel boşluk veya ASCII dışı karakter içeren girdide RangeError fırlatır | passed |
| toCamel > toCamel rakam içeren parçaları korur: page_2_size -> page2Size | passed |
| toCamel > toCamel snake_case adını camelCase yapar: snake_case -> snakeCase | passed |
| toCamel > toCamel sınır karakterlerini kabul eder: a_9 -> a9 | passed |
| toCamel > toCamel tire içeren girdide RangeError fırlatır | passed |
| toSnake > toSnake ASCII dışı harf içeren girdide RangeError fırlatır | passed |
| toSnake > toSnake PascalCase adında baştaki büyük harfe alt çizgi koymaz: PascalCase -> pascal_case | passed |
| toSnake > toSnake ardışık büyük harfleri tek tek ayırır: parseHTTP -> parse_h_t_t_p | passed |
| toSnake > toSnake baştaki tek büyük harfi alt çizgisiz küçük harfe çevirir: Name -> name | passed |
| toSnake > toSnake boş dize için boş dize döndürür | passed |
| toSnake > toSnake camelCase adını snake_case yapar: camelCase -> camel_case | passed |
| toSnake > toSnake rakamları olduğu gibi korur: version2Beta -> version2_beta | passed |
| toSnake > toSnake sınır karakterlerini kabul eder: AZaz09 -> a_zaz09 | passed |
| toSnake > toSnake tek büyük harfli girdiyi küçük harfe çevirir: A -> a | passed |
| toSnake > toSnake tire içeren girdide RangeError fırlatır | passed |
