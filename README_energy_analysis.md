# Energy Analysis

A pure Python standard-library library for analysing hourly electricity consumption of a building.

## Input

History is either:

- a list of days, where each day is a list of exactly 24 non-negative finite numbers, or
- a flat list of hourly readings. For anomaly detection its length must be a multiple of 24. For forecasting and recommendations it must contain at least 24 readings.

Malformed input raises ValueError.

## Functions

- detect_anomalies(history) returns the sorted hour-of-day indices (0 to 23) whose value on any day is strictly greater than 1.5 times the mean of the same hour in the other days. Equal values are not flagged. With fewer than two days the result is an empty list.
- forecast_consumption(history, horizon) returns a list of exactly horizon floats. Each future hour is the mean of the same hour of day in the history, and the 24-hour pattern repeats.
- generate_recommendations(history, anomalies) returns a list of Turkish text messages: one for each anomalous hour and one for each peak hour, where a peak hour is an hour whose mean is strictly greater than 1.5 times the overall mean. A flat history with no anomalies and no peaks gives an empty list.

## Comparison rules

All threshold comparisons use exact fractions, so a value exactly at 1.5 times the baseline is not flagged, while any value above it is. A positive value against a zero baseline is flagged.
