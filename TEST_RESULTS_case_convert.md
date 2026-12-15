# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_feature.test.ts`, the acceptance suite the task owner approved before any code was written (ts5cd3c0bea81f).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 16 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| toCamel > toCamel: ASCII harf, rakam ve _ dışında karakter içeren ad RangeError fırlatır: foo-bar | passed |
| toCamel > toCamel: _ içermeyen küçük harfli ad aynen döner: foo -> foo | passed |
| toCamel > toCamel: ardışık _ ile oluşan boş parça atılır: foo__bar -> fooBar | passed |
| toCamel > toCamel: baştaki _ ile oluşan boş parça atılır: _foo_bar -> fooBar | passed |
| toCamel > toCamel: boş dize boş dize döndürür | passed |
| toCamel > toCamel: boşluk içeren ad RangeError fırlatır: foo bar | passed |
| toCamel > toCamel: snake_case parçalarının ilki küçük, sonrakilerin ilk harfi büyük olur: foo_bar_baz -> fooBarBaz | passed |
| toSnake > toSnake: ASCII dışı harf içeren ad RangeError fırlatır: héllo | passed |
| toSnake > toSnake: ASCII harf, rakam ve _ dışında karakter içeren ad RangeError fırlatır: foo-bar | passed |
| toSnake > toSnake: ASCII harf, rakam ve _ içeren ad hata fırlatmaz: aB_c -> a_b_c | passed |
| toSnake > toSnake: PascalCase adda baştaki büyük harften önce _ konmaz: FooBar -> foo_bar | passed |
| toSnake > toSnake: ardışık büyük harfler tek tek ayrılır: parseHTTP -> parse_h_t_t_p | passed |
| toSnake > toSnake: boş dize boş dize döndürür | passed |
| toSnake > toSnake: büyük harf içermeyen ad küçük harfle aynen döner: foo -> foo | passed |
| toSnake > toSnake: camelCase adı her büyük harften önce _ koyar ve küçük harfe çevirir: fooBar -> foo_bar | passed |
| toSnake > toSnake: rakamlar olduğu gibi kalır ve büyük harften önce _ konur: item2Count -> item2_count | passed |
