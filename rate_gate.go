package product

import "errors"

// ErrConfig reports an invalid capacity, refill or interval.
var ErrConfig = errors.New("invalid configuration")

// ErrCost reports a cost below 1 or above the key's capacity.
var ErrCost = errors.New("invalid cost")

// Decision is the result of a Take call.
type Decision struct {
	Allowed    bool
	Left       int
	RetryAfter int64
}

type bucket struct {
	cap    int
	tokens int
	// next is the moment of the next refill; refills happen at next, next+every, ...
	next int64
}

// Gate is a per-key token bucket rate limiter driven by caller-supplied time.
type Gate struct {
	capacity int
	refill   int
	every    int64
	buckets  map[string]*bucket
	blocks   map[string]int64
}

// NewGate creates a Gate with the default capacity, refill amount and refill interval (ms).
func NewGate(capacity, refill int, every int64) (*Gate, error) {
	if capacity < 1 || refill < 1 || every < 1 {
		return nil, ErrConfig
	}
	return &Gate{
		capacity: capacity,
		refill:   refill,
		every:    every,
		buckets:  make(map[string]*bucket),
		blocks:   make(map[string]int64),
	}, nil
}

// project returns the token count and next refill moment as of now, without storing them.
func (g *Gate) project(tokens int, next int64, capacity int, now int64) (int, int64) {
	if now < next {
		return tokens, next
	}
	n := (now-next)/g.every + 1
	next += n * g.every
	remaining := capacity - tokens
	if remaining <= 0 {
		return capacity, next
	}
	if n >= int64(remaining) {
		return capacity, next
	}
	// n < remaining here; n*refill < remaining unless the refill fills the bucket.
	need := (int64(remaining) + n - 1) / n
	if int64(g.refill) >= need {
		return capacity, next
	}
	tokens += int(n) * g.refill
	if tokens > capacity {
		tokens = capacity
	}
	return tokens, next
}

// Take tries to spend cost tokens for key at time now (ms).
func (g *Gate) Take(key string, cost int, now int64) (Decision, error) {
	if cost < 1 {
		return Decision{}, ErrCost
	}
	b, ok := g.buckets[key]
	capacity := g.capacity
	if ok {
		capacity = b.cap
	}
	if cost > capacity {
		return Decision{}, ErrCost
	}
	if !ok {
		b = &bucket{cap: g.capacity, tokens: g.capacity, next: now + g.every}
		g.buckets[key] = b
	}
	tokens, next := g.project(b.tokens, b.next, b.cap, now)
	b.tokens, b.next = tokens, next

	until, hasBlock := g.blocks[key]
	blocked := hasBlock && now < until

	at := now
	if tokens < cost {
		k := (int64(cost-tokens) + int64(g.refill) - 1) / int64(g.refill)
		at = next + (k-1)*g.every
	}
	if blocked && until > at {
		at = until
	}
	if at == now {
		b.tokens -= cost
		return Decision{Allowed: true, Left: b.tokens, RetryAfter: 0}, nil
	}
	return Decision{Allowed: false, Left: tokens, RetryAfter: at - now}, nil
}

// Left returns the tokens currently available for key at time now. It does not record unseen keys.
func (g *Gate) Left(key string, now int64) int {
	b, ok := g.buckets[key]
	if !ok {
		return g.capacity
	}
	tokens, _ := g.project(b.tokens, b.next, b.cap, now)
	return tokens
}

// SetCapacity changes the capacity of key only, clipping stored tokens to the new capacity.
func (g *Gate) SetCapacity(key string, capacity int, now int64) error {
	if capacity < 1 {
		return ErrConfig
	}
	b, ok := g.buckets[key]
	if !ok {
		g.buckets[key] = &bucket{cap: capacity, tokens: capacity, next: now + g.every}
		return nil
	}
	tokens, next := g.project(b.tokens, b.next, b.cap, now)
	if tokens > capacity {
		tokens = capacity
	}
	b.cap = capacity
	b.tokens = tokens
	b.next = next
	return nil
}

// Block rejects Take for key while now < until. A new Block replaces the previous one.
func (g *Gate) Block(key string, until int64) {
	g.blocks[key] = until
}
