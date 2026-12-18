package product

import (
	"container/list"
	"errors"
)

// ErrCapacity is returned by New when the capacity is less than 1.
var ErrCapacity = errors.New("capacity must be at least 1")

// ErrTTL is returned by Put when the ttl is negative.
var ErrTTL = errors.New("ttl must not be negative")

type entry[K comparable, V any] struct {
	key       K
	value     V
	expires   bool
	expiresAt int64
}

func (e *entry[K, V]) expired(now int64) bool {
	return e.expires && now >= e.expiresAt
}

// Cache is a generic LRU cache with per-entry expiry.
type Cache[K comparable, V any] struct {
	capacity int
	items    map[K]*list.Element
	order    *list.List // front = most recent
	onEvict  func(key K, value V, reason string)
	hits     int
	misses   int
}

// New creates a cache holding at most capacity entries.
func New[K comparable, V any](capacity int) (*Cache[K, V], error) {
	if capacity < 1 {
		return nil, ErrCapacity
	}
	return &Cache[K, V]{
		capacity: capacity,
		items:    make(map[K]*list.Element),
		order:    list.New(),
	}, nil
}

// removeElem unlinks an element from the cache without notifying.
func (c *Cache[K, V]) removeElem(el *list.Element) *entry[K, V] {
	e := el.Value.(*entry[K, V])
	c.order.Remove(el)
	delete(c.items, e.key)
	return e
}

// notify runs the callback, if any, for a removed entry.
func (c *Cache[K, V]) notify(e *entry[K, V], reason string) {
	if c.onEvict != nil {
		c.onEvict(e.key, e.value, reason)
	}
}

// removeExpired removes all expired entries, least recent first.
func (c *Cache[K, V]) removeExpired(now int64) {
	var expired []*entry[K, V]
	for el := c.order.Back(); el != nil; el = el.Prev() {
		e := el.Value.(*entry[K, V])
		if e.expired(now) {
			expired = append(expired, e)
		}
	}
	for _, e := range expired {
		if el, ok := c.items[e.key]; ok {
			c.removeElem(el)
		}
		c.notify(e, "expired")
	}
}

// evictLeast removes the least recent entry with reason capacity.
func (c *Cache[K, V]) evictLeast() {
	el := c.order.Back()
	if el == nil {
		return
	}
	e := c.removeElem(el)
	c.notify(e, "capacity")
}

// Put stores value under key with the given ttl (0 means never expires).
func (c *Cache[K, V]) Put(key K, value V, now, ttl int64) error {
	if ttl < 0 {
		return ErrTTL
	}
	if el, ok := c.items[key]; ok {
		e := el.Value.(*entry[K, V])
		if !e.expired(now) {
			c.setEntry(e, value, now, ttl)
			c.order.MoveToFront(el)
			return nil
		}
		// Expired entry for this key: treat as a new key.
		c.removeExpired(now)
	} else if len(c.items) >= c.capacity {
		c.removeExpired(now)
	}
	for len(c.items) >= c.capacity {
		c.evictLeast()
	}
	e := &entry[K, V]{key: key}
	c.setEntry(e, value, now, ttl)
	c.items[key] = c.order.PushFront(e)
	return nil
}

func (c *Cache[K, V]) setEntry(e *entry[K, V], value V, now, ttl int64) {
	e.value = value
	if ttl > 0 {
		e.expires = true
		e.expiresAt = now + ttl
	} else {
		e.expires = false
		e.expiresAt = 0
	}
}

// Get returns the live value for key, marking it most recent and counting a hit or miss.
func (c *Cache[K, V]) Get(key K, now int64) (V, bool) {
	var zero V
	el, ok := c.items[key]
	if !ok {
		c.misses++
		return zero, false
	}
	e := el.Value.(*entry[K, V])
	if e.expired(now) {
		c.removeElem(el)
		c.notify(e, "expired")
		c.misses++
		return zero, false
	}
	c.hits++
	c.order.MoveToFront(el)
	return e.value, true
}

// Peek returns the live value for key without changing recency or stats.
func (c *Cache[K, V]) Peek(key K, now int64) (V, bool) {
	var zero V
	el, ok := c.items[key]
	if !ok {
		return zero, false
	}
	e := el.Value.(*entry[K, V])
	if e.expired(now) {
		return zero, false
	}
	return e.value, true
}

// Delete removes a live entry for key without callback, reporting whether it was removed.
func (c *Cache[K, V]) Delete(key K, now int64) bool {
	el, ok := c.items[key]
	if !ok {
		return false
	}
	if el.Value.(*entry[K, V]).expired(now) {
		return false
	}
	c.removeElem(el)
	return true
}

// Len counts live entries at the given time.
func (c *Cache[K, V]) Len(now int64) int {
	n := 0
	for _, el := range c.items {
		if !el.Value.(*entry[K, V]).expired(now) {
			n++
		}
	}
	return n
}

// Keys lists live keys, most recent first.
func (c *Cache[K, V]) Keys(now int64) []K {
	keys := make([]K, 0, len(c.items))
	for el := c.order.Front(); el != nil; el = el.Next() {
		e := el.Value.(*entry[K, V])
		if !e.expired(now) {
			keys = append(keys, e.key)
		}
	}
	return keys
}

// SetOnEvict sets the callback for removals with reason expired or capacity.
// Passing nil clears it.
func (c *Cache[K, V]) SetOnEvict(fn func(key K, value V, reason string)) {
	c.onEvict = fn
}

// Stats returns the number of Get hits and misses.
func (c *Cache[K, V]) Stats() (hits, misses int) {
	return c.hits, c.misses
}
