package product

import "strings"

func errBody(msg string) map[string]any {
	return map[string]any{"error": msg}
}

func splitLinkPath(path string) []string {
	trimmed := strings.Trim(path, "/")
	if trimmed == "" {
		return nil
	}
	return strings.Split(trimmed, "/")
}

// HandleRedirect routes a request to the redirect service and returns the status and JSON-like body.
func HandleRedirect(s *RedirectService, method, path string, body map[string]string) (int, map[string]any) {
	if s == nil {
		s = NewRedirectService()
	}
	parts := splitLinkPath(path)
	if len(parts) == 0 || parts[0] != "links" {
		return 404, errBody("yol bulunamadı")
	}

	switch {
	case method == "POST" && len(parts) == 1:
		url, ok := body["url"]
		if !ok {
			return 400, errBody("url gerekli")
		}
		code, err := s.Shorten(url, body["code"])
		if err != nil {
			return 400, errBody(err.Error())
		}
		return 201, map[string]any{"code": code}

	case method == "GET" && len(parts) == 2:
		url, err := s.Resolve(parts[1])
		if err != nil {
			return 404, errBody(err.Error())
		}
		return 302, map[string]any{"location": url}

	case method == "GET" && len(parts) == 3 && parts[2] == "stats":
		url, err := s.URL(parts[1])
		if err != nil {
			return 404, errBody(err.Error())
		}
		hits, err := s.Hits(parts[1])
		if err != nil {
			return 404, errBody(err.Error())
		}
		return 200, map[string]any{"url": url, "hits": hits}

	case method == "DELETE" && len(parts) == 2:
		if err := s.Remove(parts[1]); err != nil {
			return 404, errBody(err.Error())
		}
		return 204, map[string]any{}
	}

	return 404, errBody("yol bulunamadı")
}
