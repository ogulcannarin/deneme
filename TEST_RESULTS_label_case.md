# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `label_case.test.ts`, the acceptance suite the task owner approved before any code was written (ts100e73d805d4).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 19 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| toCamel > toCamel ASCII dışı harf içeren girdide RangeError fırlatır (añ) | passed |
| toCamel > toCamel ASCII harf, rakam ve _ dışında karakter içeren girdide RangeError fırlatır (foo-bar) | passed |
| toCamel > toCamel art arda _ ile oluşan boş parçaları atar: foo__bar -> fooBar | passed |
| toCamel > toCamel birden fazla art arda _ içeren girdide de boş parçaları atar: a___b_c -> aBC | passed |
| toCamel > toCamel boş dizeye boş dize döndürür | passed |
| toCamel > toCamel boşluk içeren girdide RangeError fırlatır (foo bar) | passed |
| toCamel > toCamel ilk parçayı küçük harfe çevirir: FOO_bar -> fooBar | passed |
| toCamel > toCamel rakamla başlayan sonraki parçada ilk karakteri değiştirmez: a_1 -> a1 | passed |
| toCamel > toCamel snake_case adını camelCase yapar: foo_bar -> fooBar | passed |
| toCamel > toCamel sonraki parçalarda ilk harf dışını olduğu gibi bırakır: foo_BAR -> fooBAR | passed |
| toSnake > toSnake ASCII dışı harf içeren girdide RangeError fırlatır (añ) | passed |
| toSnake > toSnake ASCII harf, rakam ve _ dışında karakter içeren girdide RangeError fırlatır (foo-bar) | passed |
| toSnake > toSnake PascalCase adında baştaki büyük harfe _ koymaz (UserName -> user_name) | passed |
| toSnake > toSnake art arda büyük harfleri tek tek ayırır: parseHTTP -> parse_h_t_t_p | passed |
| toSnake > toSnake boş dizeye boş dize döndürür | passed |
| toSnake > toSnake boşluk içeren girdide RangeError fırlatır (foo bar) | passed |
| toSnake > toSnake camelCase adını snake_case yapar: her büyük harften önce _ konur ve tüm harfler küçük olur (userName - | passed |
| toSnake > toSnake girdideki mevcut _ karakterlerini korur ve büyük harften önce ayrıca _ ekler: foo_Bar -> foo__bar | passed |
| toSnake > toSnake rakamları olduğu gibi bırakır: item2Name -> item2_name | passed |
