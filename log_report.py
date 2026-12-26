'''Command-line entry point for the web access log analyser.'''

import argparse
from datetime import datetime, timezone

from log_stats import analyze_log


def _format_window_start(epoch: int) -> str:
    moment = datetime.fromtimestamp(epoch, tz=timezone.utc)
    return moment.strftime('%Y-%m-%d %H:%M:%S UTC')


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description='Analyse a combined-format web access log.')
    parser.add_argument('log_file', help='path to the access log file')
    parser.add_argument(
        '--window',
        type=int,
        default=60,
        help='window size in seconds (positive integer, default 60)',
    )
    parser.add_argument(
        '--min-requests',
        type=int,
        default=None,
        help='minimum request count for a spike window (positive integer, optional)',
    )
    args = parser.parse_args(argv)

    if args.window <= 0:
        parser.error('--window must be a positive integer')
    if args.min_requests is not None and args.min_requests <= 0:
        parser.error('--min-requests must be a positive integer')

    try:
        stats = analyze_log(args.log_file, args.window, min_requests=args.min_requests)
    except FileNotFoundError:
        parser.error(f'no such file: {args.log_file}')
    except ValueError as exc:
        parser.error(str(exc))

    print(f'requests: {stats.total_requests}')
    rate_percent = stats.error_rate * 100
    print(f'error rate: {rate_percent:.1f}%')
    print(f'unreadable lines: {stats.unreadable_lines}')
    for ip, count in sorted(stats.ip_counts.items(), key=lambda item: (-item[1], item[0])):
        print(f'{ip}: {count} requests')
    for window_start, count in stats.spikes:
        start_text = _format_window_start(window_start)
        print(f'spike window_start={start_text} count={count}')


if __name__ == '__main__':
    main()
