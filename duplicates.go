package product

import "sort"

// FindDuplicates groups the given files by exact byte-for-byte content.
// The keys of files are file names and the values are their contents.
// Only groups with two or more files are returned. Names within each group
// are sorted, and the groups are ordered by their first name. Empty input
// returns no groups.
func FindDuplicates(files map[string]string) [][]string {
	byContent := make(map[string][]string)
	for name, content := range files {
		byContent[content] = append(byContent[content], name)
	}

	var groups [][]string
	for _, names := range byContent {
		if len(names) < 2 {
			continue
		}
		sort.Strings(names)
		groups = append(groups, names)
	}

	sort.Slice(groups, func(i, j int) bool {
		return groups[i][0] < groups[j][0]
	})
	return groups
}
