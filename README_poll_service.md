# Poll service and API

This package contains two standard-library modules.

- poll_service.py: the PollService class. It keeps polls in memory, numbers them 1, 2, 3 and so on, and enforces the validation rules for questions, options, voters and closed polls.
- poll_api.py: the handle(service, method, path, body=None) function. It maps POST /polls, POST /polls/<id>/votes, POST /polls/<id>/close and GET /polls/<id> onto the service and returns (status, body) tuples.

Validation rules:
- Only the exact empty string counts as empty. Whitespace-only values are accepted.
- Option duplicates are detected by exact, case-sensitive string equality.
- Wrong-typed values are rejected with 400 for poll creation and with 409 for votes.
- For votes, a missing poll is reported as 404 before any body or option check.
- Every error response body has the form {'error': text}.
