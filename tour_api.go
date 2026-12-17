package product

import (
	"errors"
	"strconv"
	"strings"
)

// HandleTour routes a request to the tour service and returns a status code and JSON-like body.
func HandleTour(s *TourService, method, path string, body map[string]string) (int, map[string]any) {
	parts := splitTourPath(path)
	switch {
	case method == "POST" && len(parts) == 1 && parts[0] == "tours":
		return createTourAPI(s, body)
	case method == "POST" && len(parts) == 3 && parts[0] == "tours" && parts[2] == "bookings":
		id, ok := parseTourID(parts[1])
		if !ok {
			return errBody(404, "not found")
		}
		return bookTourAPI(s, id, body["person"])
	case method == "DELETE" && len(parts) == 4 && parts[0] == "tours" && parts[2] == "bookings":
		id, ok := parseTourID(parts[1])
		if !ok {
			return errBody(404, "not found")
		}
		return cancelTourAPI(s, id, parts[3])
	case method == "GET" && len(parts) == 2 && parts[0] == "tours":
		id, ok := parseTourID(parts[1])
		if !ok {
			return errBody(404, "not found")
		}
		return getTourAPI(s, id)
	case method == "PATCH" && len(parts) == 2 && parts[0] == "tours":
		id, ok := parseTourID(parts[1])
		if !ok {
			return errBody(404, "not found")
		}
		return renameTourAPI(s, id, body["name"])
	}
	return errBody(404, "not found")
}

func splitTourPath(path string) []string {
	p := strings.Trim(path, "/")
	if p == "" {
		return nil
	}
	return strings.Split(p, "/")
}

func parseTourID(s string) (int, bool) {
	id, err := strconv.Atoi(s)
	if err != nil {
		return 0, false
	}
	return id, true
}

func errBody(code int, msg string) (int, map[string]any) {
	return code, map[string]any{"error": msg}
}

func createTourAPI(s *TourService, body map[string]string) (int, map[string]any) {
	name, hasName := body["name"]
	capRaw, hasCap := body["capacity"]
	if !hasName || !hasCap {
		return errBody(400, "name and capacity are required")
	}
	capacity, err := strconv.Atoi(capRaw)
	if err != nil {
		return errBody(400, "capacity must be a decimal number")
	}
	id, err := s.Create(name, capacity)
	if err != nil {
		return errBody(400, err.Error())
	}
	return 201, map[string]any{"id": id}
}

func bookTourAPI(s *TourService, id int, person string) (int, map[string]any) {
	if err := s.Book(id, person); err != nil {
		return tourErrStatus(err)
	}
	info, err := s.Info(id)
	if err != nil {
		return tourErrStatus(err)
	}
	return 201, map[string]any{"remaining": info.Remaining}
}

func cancelTourAPI(s *TourService, id int, person string) (int, map[string]any) {
	if err := s.Cancel(id, person); err != nil {
		return tourErrStatus(err)
	}
	info, err := s.Info(id)
	if err != nil {
		return tourErrStatus(err)
	}
	return 200, map[string]any{"remaining": info.Remaining}
}

func getTourAPI(s *TourService, id int) (int, map[string]any) {
	info, err := s.Info(id)
	if err != nil {
		return tourErrStatus(err)
	}
	return 200, tourInfoBody(info)
}

// renameTourAPI handles PATCH /tours/<id>. A missing tour is 404 (checked first),
// an invalid or missing name is 400, success returns the same body as GET.
func renameTourAPI(s *TourService, id int, name string) (int, map[string]any) {
	if err := s.Rename(id, name); err != nil {
		if errors.Is(err, ErrTourNotFound) {
			return errBody(404, err.Error())
		}
		return errBody(400, err.Error())
	}
	info, err := s.Info(id)
	if err != nil {
		return tourErrStatus(err)
	}
	return 200, tourInfoBody(info)
}

func tourInfoBody(info TourInfo) map[string]any {
	return map[string]any{
		"name":      info.Name,
		"capacity":  info.Capacity,
		"remaining": info.Remaining,
		"attendees": info.Attendees,
	}
}

func tourErrStatus(err error) (int, map[string]any) {
	switch {
	case errors.Is(err, ErrTourNotFound):
		return errBody(404, err.Error())
	case errors.Is(err, ErrTourRule):
		return errBody(409, err.Error())
	default:
		return errBody(500, err.Error())
	}
}
