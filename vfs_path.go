package product

import (
    "errors"
    "strings"
)

// ErrPath is returned for syntactically invalid or out-of-root paths.
var ErrPath = errors.New("invalid path")

// Clean normalizes an absolute path: duplicate slashes collapse, trailing
// slash is dropped, "." is ignored, ".." moves to the parent directory.
// Escaping above the root, or a relative path, yields ErrPath.
func Clean(path string) (string, error) {
    if !strings.HasPrefix(path, "/") {
        return "", ErrPath
    }
    var stack []string
    for _, seg := range strings.Split(path, "/") {
        switch seg {
        case "", ".":
        case "..":
            if len(stack) == 0 {
                return "", ErrPath
            }
            stack = stack[:len(stack)-1]
        default:
            stack = append(stack, seg)
        }
    }
    if len(stack) == 0 {
        return "/", nil
    }
    return "/" + strings.Join(stack, "/"), nil
}

// SplitPath cleans path and splits it into parent directory and final name.
// The root has no name and yields ErrPath.
func SplitPath(path string) (string, string, error) {
    c, err := Clean(path)
    if err != nil {
        return "", "", err
    }
    if c == "/" {
        return "", "", ErrPath
    }
    i := strings.LastIndex(c, "/")
    dir := c[:i]
    if dir == "" {
        dir = "/"
    }
    return dir, c[i+1:], nil
}

// splitClean returns the path components of the cleaned path (nil for root).
func splitClean(path string) ([]string, error) {
    c, err := Clean(path)
    if err != nil {
        return nil, err
    }
    if c == "/" {
        return nil, nil
    }
    return strings.Split(c[1:], "/"), nil
}
