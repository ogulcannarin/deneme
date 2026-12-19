# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_weak_links.py`, the acceptance suite the task owner approved before any code was written (ts91b03f55d87b).
- Run: docker sandbox, `python -m unittest -v test_weak_links.py`.
- Result: 33 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_chain_of_5000_devices | passed |
| test_critical_devices_sorted_across_parts | passed |
| test_critical_links_sorted_list | passed |
| test_cycle_has_no_critical_device | passed |
| test_cycle_has_no_critical_link | passed |
| test_cycle_of_5000_devices_one_group | passed |
| test_direction_does_not_matter | passed |
| test_disconnected_parts_each_analysed | passed |
| test_empty_input_gives_empty_critical_devices | passed |
| test_empty_input_gives_empty_critical_links | passed |
| test_empty_input_gives_empty_groups | passed |
| test_every_device_in_exactly_one_group | passed |
| test_example_critical_device | passed |
| test_example_critical_link | passed |
| test_example_groups | passed |
| test_groups_sorted_by_first_name | passed |
| test_only_self_link_gives_no_critical_link | passed |
| test_parallel_cables_do_not_hide_critical_device | passed |
| test_parallel_pair_is_not_critical | passed |
| test_parallel_pair_is_one_group | passed |
| test_path_middle_is_critical | passed |
| test_plain_string_order_uppercase_first | passed |
| test_self_link_device_appears_in_its_own_group | passed |
| test_self_link_device_exists_but_not_critical | passed |
| test_self_link_device_is_alone | passed |
| test_self_link_is_never_critical | passed |
| test_single_cable_gives_two_groups | passed |
| test_single_cable_is_critical | passed |
| test_star_center_is_critical | passed |
| test_triple_parallel_with_bridge | passed |
| test_tuple_names_in_alphabetical_order | passed |
| test_two_device_network_has_no_critical_device | passed |
| test_two_triangles_joined_by_bridge | passed |

Run them locally from this folder: `python -m unittest -v test_weak_links.py`.
