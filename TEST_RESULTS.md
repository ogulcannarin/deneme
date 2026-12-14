# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_feature.py`, the acceptance suite the task owner approved before any code was written (ts1f360d293c07).
- Run: docker sandbox, `python -m unittest -v test_feature.py`.
- Result: 25 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_boundary_values_accepted_and_just_outside_rejected | passed |
| test_compare_rejects_bad_counts_duplicates_and_unknown_ids | passed |
| test_compare_returns_vehicles_in_input_order | passed |
| test_constructor_rejects_empty_or_non_str_path | passed |
| test_create_returns_id_and_eight_keys | passed |
| test_data_survives_new_service_on_same_file | passed |
| test_delete_is_soft_and_hides_vehicle | passed |
| test_enum_values_accepted_others_rejected | passed |
| test_estimate_is_non_negative_and_repeatable | passed |
| test_find_similar_excludes_source_and_deleted_and_respects_limit | passed |
| test_find_similar_ranks_closest_first | passed |
| test_get_and_list_return_created_vehicles | passed |
| test_invalid_payloads_raise_value_error_and_write_nothing | passed |
| test_invalid_update_raises_and_keeps_stored_values | passed |
| test_list_filters_and_pagination | passed |
| test_missing_vehicle_raises_lookup_error | passed |
| test_older_and_higher_mileage_vehicles_estimate_lower | passed |
| test_price_history_kept_after_delete | passed |
| test_price_history_records_creation_and_price_changes | passed |
| test_rest_crud_end_to_end | passed |
| test_rest_data_persists_across_apps_on_same_file | passed |
| test_rest_docs_and_openapi_available | passed |
| test_rest_invalid_input_gives_422 | passed |
| test_rest_valuation_endpoint_returns_non_negative_value | passed |
| test_update_partial_keeps_other_fields | passed |

Run them locally from this folder: `python -m unittest -v test_feature.py`.

# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_feature.test.ts`, the acceptance suite the task owner approved before any code was written (ts04188ad2cecd).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 13 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| Inventory.add > add qty değerlerini sku stoğuna toplar: add("apple",3) ve add("apple",2) sonrasında count("apple") 5 dön | passed |
| Inventory.add > boş sku ile add çağrısı RangeError fırlatır ve hiçbir sku stoka eklenmez (skus() boş kalır) | passed |
| Inventory.add > qty pozitif tam sayı değilse (0, -1, 1.5, NaN, Infinity) add RangeError fırlatır ve stok değişmez | passed |
| Inventory.add > qty tam olarak 1 olduğunda add kabul edilir ve count 1 döndürür (alt sınır) | passed |
| Inventory.count > bilinmeyen sku için count 0 döndürür | passed |
| Inventory.remove > bilinmeyen sku için remove Error fırlatır (stok 0 kabul edilir) | passed |
| Inventory.remove > mevcut stok tam olarak qty kadarsa remove kabul edilir ve count 0 döndürür (sınır değer) | passed |
| Inventory.remove > qty pozitif tam sayı değilse (0, -1, 1.5, NaN, Infinity) remove RangeError fırlatır ve stok değişmez | passed |
| Inventory.remove > remove qty kadar stoktan düşer: add 5 sonra remove 2 ile count 3 olur | passed |
| Inventory.remove > stoktan fazla qty çıkarılmaya çalışılırsa remove Error fırlatır ve stok değişmez | passed |
| Inventory.skus > skus yalnızca stoğu 0dan büyük olan sku leri alfabetik sırayla döndürür | passed |
| Inventory.skus > yeni oluşturulmuş envanterde skus boş dizi döndürür | passed |
| hata durumlarında stok değişmez > başarısız remove çağrısından sonra count ve skus önceki değerlerini korur | passed |
