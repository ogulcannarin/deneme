# In-memory poll service using only the standard library.


class Poll:
    def __init__(self, question: str, options: list[str]) -> None:
        self.question: str = question
        self.options: list[str] = options
        self.closed: bool = False
        self.votes: dict[str, str] = {}


class PollService:
    def __init__(self) -> None:
        self._polls: dict[int, Poll] = {}
        self._next_id: int = 1

    def _get(self, poll_id: int) -> Poll:
        poll = self._polls.get(poll_id)
        if poll is None:
            raise KeyError(f'poll {poll_id} not found')
        return poll

    def create(self, question: str, options: list[str]) -> int:
        if not isinstance(question, str):
            raise ValueError('question must be a string')
        if question == '':
            raise ValueError('question must not be empty')
        if not isinstance(options, list):
            raise ValueError('options must be a list')
        if len(options) < 2:
            raise ValueError('at least two options are required')
        for option in options:
            if not isinstance(option, str):
                raise ValueError('options must be strings')
            if option == '':
                raise ValueError('options must not be empty')
        if len(set(options)) != len(options):
            raise ValueError('options must be unique')
        poll_id = self._next_id
        self._polls[poll_id] = Poll(question, list(options))
        self._next_id += 1
        return poll_id

    def has_voted(self, poll_id: int, voter: str) -> bool:
        poll = self._get(poll_id)
        return voter in poll.votes

    def vote(self, poll_id: int, voter: str, option: str) -> None:
        poll = self._get(poll_id)
        if not isinstance(voter, str) or voter == '':
            raise ValueError('voter must be a non-empty string')
        if not isinstance(option, str) or option not in poll.options:
            raise ValueError('option is not part of this poll')
        if poll.closed:
            raise ValueError('poll is closed')
        poll.votes[voter] = option

    def close(self, poll_id: int) -> None:
        poll = self._get(poll_id)
        poll.closed = True

    def results(self, poll_id: int) -> dict[str, int]:
        poll = self._get(poll_id)
        counts: dict[str, int] = {option: 0 for option in poll.options}
        for choice in poll.votes.values():
            counts[choice] += 1
        return counts

    def winner(self, poll_id: int) -> str | None:
        counts = self.results(poll_id)
        top = max(counts.values())
        if top == 0:
            return None
        leaders = [option for option, count in counts.items() if count == top]
        if len(leaders) != 1:
            return None
        return leaders[0]

    def is_open(self, poll_id: int) -> bool:
        poll = self._get(poll_id)
        return not poll.closed

    def question(self, poll_id: int) -> str:
        poll = self._get(poll_id)
        return poll.question

    def options(self, poll_id: int) -> list[str]:
        poll = self._get(poll_id)
        return list(poll.options)

    def add_option(self, poll_id: int, option: str) -> list[str]:
        poll = self._get(poll_id)
        if not isinstance(option, str) or option == '':
            raise ValueError('option must be a non-empty string')
        if option in poll.options:
            raise ValueError('option already exists')
        if poll.closed:
            raise ValueError('poll is closed')
        poll.options.append(option)
        return list(poll.options)

    def percentages(self, poll_id: int) -> dict[str, float]:
        counts = self.results(poll_id)
        total = sum(counts.values())
        if total == 0:
            return {option: 0.0 for option in counts}
        return {option: round(count * 100 / total, 1) for option, count in counts.items()}
