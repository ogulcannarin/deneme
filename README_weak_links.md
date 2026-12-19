# weak_links

Standard-library helpers for finding single points of failure in an undirected network given as a list of cables `(a, b)`.

## Functions

- `critical_links(links)`: cables whose loss splits a previously connected part of the network. Each cable is returned as an alphabetically ordered tuple, and the list is sorted.
- `critical_devices(links)`: devices whose removal disconnects two other devices that were previously connected. Returns a sorted list of names.
- `safe_groups(links)`: groups of devices that stay connected after the loss of any single cable. Every device appears in exactly one group. Names inside a group are sorted, and groups are sorted by their first name.

## Notes

- Parallel cables are distinct and never count as critical on their own.
- Self-links never matter for connectivity, but their devices are still reported.
- Names are compared with plain Python string order.
- The traversal is iterative, so long daisy chains do not hit the recursion limit.
