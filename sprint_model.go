package product

import "errors"

// Status is the workflow state of a story.
type Status string

var (
	ErrTransition = errors.New("gecis izinli degil")
	ErrPoints     = errors.New("gecersiz puan")
	ErrUnknown    = errors.New("bilinmeyen hikaye")
	ErrDuplicate  = errors.New("tekrar eden hikaye")
	ErrDay        = errors.New("gecersiz gun")
)

const (
	StatusTodo  Status = "todo"
	StatusDoing Status = "doing"
	StatusDone  Status = "done"
)

// Story is a sprint backlog item.
type Story struct {
	ID      string
	Points  int
	Status  Status
	DoneDay int
}

// CanMove reports whether a story may move from one status to another.
// Allowed: todo->doing, doing->done, doing->todo, done->doing.
func CanMove(from, to Status) bool {
	switch from {
	case StatusTodo:
		return to == StatusDoing
	case StatusDoing:
		return to == StatusDone || to == StatusTodo
	case StatusDone:
		return to == StatusDoing
	}
	return false
}
