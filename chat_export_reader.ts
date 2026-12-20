export interface ChatMessage {
  time: string;
  author: string;
  text: string;
}

// Header: "12.03.2026 14:05 - Ayşe: selam" (author ends at the first colon).
const HEADER = /^(\d{1,2}\.\d{1,2}\.\d{4} \d{1,2}:\d{2}) - ([^:]+):(?: (.*))?$/;
// Any line that starts with a date-time stamp, used to detect author-less system lines.
const STAMP = /^\d{1,2}\.\d{1,2}\.\d{4} \d{1,2}:\d{2} - /;

export function parseChat(text: string): ChatMessage[] {
  const lines = text.split('\n');
  const out: ChatMessage[] = [];
  let current: ChatMessage | null = null;
  // Blank lines are only kept when a continuation line follows them inside a message.
  let blanks = 0;

  for (const raw of lines) {
    const line = raw.endsWith('\r') ? raw.slice(0, -1) : raw;

    const m = HEADER.exec(line);
    if (m !== null) {
      current = { time: m[1], author: m[2], text: m[3] ?? '' };
      out.push(current);
      blanks = 0;
      continue;
    }

    if (STAMP.test(line)) {
      // Time-stamped line without an author: skipped, and it ends the previous message.
      current = null;
      blanks = 0;
      continue;
    }

    if (current === null) {
      // Continuation before any header, or after a skipped line: dropped.
      blanks = 0;
      continue;
    }

    if (line === '') {
      blanks++;
      continue;
    }

    current.text += '\n'.repeat(blanks + 1) + line;
    blanks = 0;
  }

  return out;
}

export function countByAuthor(text: string): Record<string, number> {
  const counts = new Map<string, number>();
  for (const msg of parseChat(text)) {
    counts.set(msg.author, (counts.get(msg.author) ?? 0) + 1);
  }
  return Object.fromEntries(counts);
}
