# Log Analyser

A streaming analyser for nginx/Apache combined-format web access logs. It reads the file one line at a time, so large logs are never loaded into memory.

It reports:

- the total number of requests,
- the 5xx error rate,
- the request count per IP address,
- traffic spike windows, where a window's count is more than 3 times the average window count.

## Usage

Analyse a log with the default 60-second windows:

```
python log_report.py access.log
```

Use 1-hour windows instead:

```
python log_report.py access.log --window 3600
```

The window size must be a positive integer. A missing file or an invalid window size ends with exit code 2.
