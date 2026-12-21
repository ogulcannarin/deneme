import argparse

from tracker import Tracker

USAGE = 'Commands: add NAME HH:MM[,HH:MM] COUNT | set NAME COUNT | list | quit'


def _parse_count(text: str) -> int:
    try:
        return int(text)
    except ValueError:
        raise ValueError(f'count must be a whole number, got {text!r}') from None


def _handle_add(tracker: Tracker, args: list[str]) -> list[str]:
    if len(args) < 3:
        raise ValueError('usage: add NAME HH:MM[,HH:MM] COUNT')
    name = ' '.join(args[:-2])
    times = [part.strip() for part in args[-2].split(',')]
    count = _parse_count(args[-1])
    tracker.add(name, times, count)
    return [f'Added {name}.']


def _handle_set(tracker: Tracker, args: list[str]) -> list[str]:
    if len(args) < 2:
        raise ValueError('usage: set NAME COUNT')
    name = ' '.join(args[:-1])
    count = _parse_count(args[-1])
    tracker.set_remaining(name, count)
    return [f'Set remaining count of {name} to {count}.']


def _handle_list(tracker: Tracker) -> list[str]:
    names = tracker.names()
    if not names:
        return ['No medicines recorded.']
    lines: list[str] = []
    for name in names:
        schedule = ', '.join(tracker.times(name))
        remaining = tracker.remaining(name)
        lines.append(f'Medicine: {name} | Times: {schedule} | Remaining: {remaining}')
    return lines


def run_command(tracker: Tracker, line: str) -> tuple[bool, list[str]]:
    """Run one typed line. Returns (keep_running, output_lines)."""
    parts = line.split()
    if not parts:
        return True, []
    command = parts[0].lower()
    args = parts[1:]
    if command == 'quit':
        return False, ['Goodbye.']
    try:
        if command == 'add':
            return True, _handle_add(tracker, args)
        if command == 'set':
            return True, _handle_set(tracker, args)
        if command == 'list':
            return True, _handle_list(tracker)
    except (ValueError, KeyError) as exc:
        message = str(exc.args[0]) if exc.args else 'invalid input'
        return True, [f'Error: {message}']
    return True, [f'Error: unknown command {parts[0]!r}. {USAGE}']


def main() -> None:
    parser = argparse.ArgumentParser(description='Track household medicines: dose times and remaining counts.')
    parser.parse_args()
    tracker = Tracker()
    print(USAGE)
    while True:
        try:
            line = input()
        except EOFError:
            break
        keep_running, output = run_command(tracker, line)
        for text in output:
            print(text)
        if not keep_running:
            break


if __name__ == '__main__':
    main()
