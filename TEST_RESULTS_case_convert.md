# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_feature.test.ts`, the acceptance suite the task owner approved before any code was written (tsdfa1033c9a5d).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 17 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| toCamel > boş parçalar atılır: a__b -> aB | passed |
| toCamel > ilk parçanın harfleri küçük olur: Abc_def -> abcDef | passed |
| toCamel > snake_case ad camelCase biçimine çevrilir: user_name -> userName | passed |
| toCamel > sondaki alt çizgiden oluşan boş parça atılır: a_b_ -> aB | passed |
| toCamel > sonraki her parçanın ilk harfi büyük olur: user_name_id -> userNameId | passed |
| toCamel > toCamel ASCII harf, rakam ve alt çizgi dışında karakterde RangeError fırlatır | passed |
| toCamel > toCamel boş dize için boş dize döndürür | passed |
| toCamel > toCamel rakam ve alt çizgiyi kabul eder: v2_item -> v2Item | passed |
| toSnake > PascalCase ad snake_case biçimine çevrilir: PascalCase -> pascal_case | passed |
| toSnake > art arda büyük harfler tek tek ayrılır: parseHTTP -> parse_h_t_t_p | passed |
| toSnake > baş dışındaki her büyük harfin önüne alt çizgi konur: fooBarBaz -> foo_bar_baz | passed |
| toSnake > baştaki büyük harfin önüne alt çizgi konmaz: Foo -> foo | passed |
| toSnake > camelCase ad snake_case biçimine çevrilir: fooBar -> foo_bar | passed |
| toSnake > rakam ve alt çizgi korunur: getV2_x -> get_v2_x | passed |
| toSnake > sonucun tüm harfleri küçük harf olur: abcXYZ -> abc_x_y_z | passed |
| toSnake > toSnake ASCII harf, rakam ve alt çizgi dışında karakterde RangeError fırlatır | passed |
| toSnake > toSnake boş dize için boş dize döndürür | passed |
