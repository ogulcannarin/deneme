/**
 * Formats a whole number of seconds as Turkish duration text, e.g.
 * 7503 -> "2 sa 5 dk 3 sn". Zero parts are omitted; 0 -> "0 sn".
 * There is no day unit, so the hour count may exceed 24.
 */
export function formatDuration(seconds: number): string {
  if (!Number.isFinite(seconds) || seconds < 0) {
    throw new RangeError("seconds must be a non-negative finite number");
  }
  const total = Math.floor(seconds);
  const hours = Math.floor(total / 3600);
  const minutes = Math.floor((total % 3600) / 60);
  const secs = total % 60;

  const parts: string[] = [];
  if (hours > 0) {
    parts.push(`${hours} sa`);
  }
  if (minutes > 0) {
    parts.push(`${minutes} dk`);
  }
  if (secs > 0) {
    parts.push(`${secs} sn`);
  }

  if (parts.length === 0) {
    return "0 sn";
  }
  return parts.join(" ");
}
