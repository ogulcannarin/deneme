package product

import (
	"strconv"
	"strings"
)

func errBody(msg string) map[string]any {
	return map[string]any{"error": msg}
}

// HandleSurvey routes a request to the survey service and returns a status and JSON-like body.
func HandleSurvey(s *SurveyService, method, path string, body map[string]string) (int, map[string]any) {
	if s == nil {
		return 404, errBody("not found")
	}
	p := strings.TrimPrefix(path, "/")
	parts := strings.Split(p, "/")

	switch {
	case len(parts) == 1 && parts[0] == "surveys":
		if method != "POST" {
			return 404, errBody("not found")
		}
		return createSurvey(s, body)

	case len(parts) == 2 && parts[0] == "surveys":
		if method != "GET" {
			return 404, errBody("not found")
		}
		id, ok := parseID(parts[1])
		if !ok {
			return 404, errBody("not found")
		}
		return getSurvey(s, id)

	case len(parts) == 3 && parts[0] == "surveys" && parts[2] == "votes":
		if method != "POST" {
			return 404, errBody("not found")
		}
		id, ok := parseID(parts[1])
		if !ok {
			return 404, errBody("not found")
		}
		return voteSurvey(s, id, body)

	case len(parts) == 3 && parts[0] == "surveys" && parts[2] == "close":
		if method != "POST" {
			return 404, errBody("not found")
		}
		id, ok := parseID(parts[1])
		if !ok {
			return 404, errBody("not found")
		}
		return closeSurvey(s, id)
	}
	return 404, errBody("not found")
}

func parseID(raw string) (int, bool) {
	id, err := strconv.Atoi(raw)
	if err != nil {
		return 0, false
	}
	return id, true
}

func createSurvey(s *SurveyService, body map[string]string) (int, map[string]any) {
	q, hasQ := body["question"]
	raw, hasOpts := body["options"]
	if !hasQ || !hasOpts {
		return 400, errBody("invalid survey")
	}
	parts := strings.Split(raw, ",")
	opts := make([]string, 0, len(parts))
	for _, o := range parts {
		opts = append(opts, strings.TrimSpace(o))
	}
	id, err := s.Create(q, opts)
	if err != nil {
		return 400, errBody("invalid survey")
	}
	return 201, map[string]any{"id": id}
}

func voteSurvey(s *SurveyService, id int, body map[string]string) (int, map[string]any) {
	if _, err := s.Question(id); err != nil {
		return 404, errBody("survey not found")
	}
	voter, hasVoter := body["voter"]
	option, hasOpt := body["option"]
	if !hasVoter || !hasOpt {
		return 409, errBody("invalid vote")
	}
	replaced, err := s.castVote(id, voter, option)
	if err != nil {
		if err == ErrSurveyNotFound {
			return 404, errBody("survey not found")
		}
		return 409, errBody("invalid vote")
	}
	res, err := s.Results(id)
	if err != nil {
		return 404, errBody("survey not found")
	}
	status := 201
	if replaced {
		status = 200
	}
	return status, map[string]any{"results": res}
}

func closeSurvey(s *SurveyService, id int) (int, map[string]any) {
	if err := s.Close(id); err != nil {
		return 404, errBody("survey not found")
	}
	w, _, err := s.Winner(id)
	if err != nil {
		return 404, errBody("survey not found")
	}
	return 200, map[string]any{"winner": w}
}

func getSurvey(s *SurveyService, id int) (int, map[string]any) {
	q, err := s.Question(id)
	if err != nil {
		return 404, errBody("survey not found")
	}
	open, err := s.IsOpen(id)
	if err != nil {
		return 404, errBody("survey not found")
	}
	res, err := s.Results(id)
	if err != nil {
		return 404, errBody("survey not found")
	}
	return 200, map[string]any{"question": q, "open": open, "results": res}
}
