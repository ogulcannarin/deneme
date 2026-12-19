package product

import (
    "errors"
    "sort"
)

var (
    ErrNotExist = errors.New("not exist")
    ErrExist    = errors.New("exist")
    ErrNotDir   = errors.New("not a directory")
    ErrIsDir    = errors.New("is a directory")
    ErrNotEmpty = errors.New("not empty")
)

type node struct {
    dir      bool
    data     []byte
    children map[string]*node
}

func newDirNode() *node {
    return &node{dir: true, children: map[string]*node{}}
}

// Tree is an in-memory file system.
type Tree struct {
    r *node
}

// NewTree returns a tree containing only the root directory.
func NewTree() *Tree {
    return &Tree{r: newDirNode()}
}

func (t *Tree) rootNode() *node {
    if t.r == nil {
        t.r = newDirNode()
    }
    return t.r
}

// lookup walks the components and returns the node at the end.
func (t *Tree) lookup(parts []string) (*node, error) {
    cur := t.rootNode()
    for _, p := range parts {
        if !cur.dir {
            return nil, ErrNotDir
        }
        c, ok := cur.children[p]
        if !ok {
            return nil, ErrNotExist
        }
        cur = c
    }
    return cur, nil
}

// parentOf returns the directory holding the last component and that name.
func (t *Tree) parentOf(parts []string) (*node, string, error) {
    n := len(parts)
    parent, err := t.lookup(parts[:n-1])
    if err != nil {
        return nil, "", err
    }
    if !parent.dir {
        return nil, "", ErrNotDir
    }
    return parent, parts[n-1], nil
}

func isPrefix(a, b []string) bool {
    if len(a) > len(b) {
        return false
    }
    for i := range a {
        if a[i] != b[i] {
            return false
        }
    }
    return true
}

func sizeOf(n *node) int {
    if !n.dir {
        return len(n.data)
    }
    total := 0
    for _, c := range n.children {
        total += sizeOf(c)
    }
    return total
}

// Mkdir creates the directory and any missing parents.
func (t *Tree) Mkdir(path string) error {
    parts, err := splitClean(path)
    if err != nil {
        return err
    }
    cur := t.rootNode()
    for i, p := range parts {
        c, ok := cur.children[p]
        if !ok {
            for _, q := range parts[i:] {
                n := newDirNode()
                cur.children[q] = n
                cur = n
            }
            return nil
        }
        if !c.dir {
            return ErrNotDir
        }
        cur = c
    }
    return nil
}

// WriteFile creates or replaces a file with a copy of data.
func (t *Tree) WriteFile(path string, data []byte) error {
    parts, err := splitClean(path)
    if err != nil {
        return err
    }
    if len(parts) == 0 {
        return ErrIsDir
    }
    parent, name, err := t.parentOf(parts)
    if err != nil {
        return err
    }
    cp := make([]byte, len(data))
    copy(cp, data)
    if c, ok := parent.children[name]; ok {
        if c.dir {
            return ErrIsDir
        }
        c.data = cp
        return nil
    }
    parent.children[name] = &node{data: cp}
    return nil
}

// ReadFile returns a copy of the file content.
func (t *Tree) ReadFile(path string) ([]byte, error) {
    parts, err := splitClean(path)
    if err != nil {
        return nil, err
    }
    n, err := t.lookup(parts)
    if err != nil {
        return nil, err
    }
    if n.dir {
        return nil, ErrIsDir
    }
    cp := make([]byte, len(n.data))
    copy(cp, n.data)
    return cp, nil
}

// List returns the sorted child names; directories end with "/".
func (t *Tree) List(path string) ([]string, error) {
    parts, err := splitClean(path)
    if err != nil {
        return nil, err
    }
    n, err := t.lookup(parts)
    if err != nil {
        return nil, err
    }
    if !n.dir {
        return nil, ErrNotDir
    }
    names := make([]string, 0, len(n.children))
    for name, c := range n.children {
        if c.dir {
            names = append(names, name+"/")
        } else {
            names = append(names, name)
        }
    }
    sort.Strings(names)
    return names, nil
}

// Delete removes a file or directory; non-empty directories need recursive.
func (t *Tree) Delete(path string, recursive bool) error {
    parts, err := splitClean(path)
    if err != nil {
        return err
    }
    if len(parts) == 0 {
        return ErrPath
    }
    parent, name, err := t.parentOf(parts)
    if err != nil {
        return err
    }
    child, ok := parent.children[name]
    if !ok {
        return ErrNotExist
    }
    if child.dir && len(child.children) > 0 && !recursive {
        return ErrNotEmpty
    }
    delete(parent.children, name)
    return nil
}

// Move relocates a file or directory with its content.
func (t *Tree) Move(from, to string) error {
    fp, err := splitClean(from)
    if err != nil {
        return err
    }
    tp, err := splitClean(to)
    if err != nil {
        return err
    }
    src, err := t.lookup(fp)
    if err != nil {
        return err
    }
    if _, err := t.lookup(tp); err == nil {
        return ErrExist
    } else if !errors.Is(err, ErrNotExist) {
        return err
    }
    if src.dir && isPrefix(fp, tp) {
        return ErrPath
    }
    dstParent, dstName, err := t.parentOf(tp)
    if err != nil {
        return err
    }
    srcParent, srcName, err := t.parentOf(fp)
    if err != nil {
        return err
    }
    delete(srcParent.children, srcName)
    dstParent.children[dstName] = src
    return nil
}

// Size returns the byte count of a file, or the total under a directory.
func (t *Tree) Size(path string) (int, error) {
    parts, err := splitClean(path)
    if err != nil {
        return 0, err
    }
    n, err := t.lookup(parts)
    if err != nil {
        return 0, err
    }
    return sizeOf(n), nil
}
