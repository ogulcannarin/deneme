const TR_MAP: Record<string, string> = {
  ç: "c",
  ğ: "g",
  ı: "i",
  İ: "i",
  ö: "o",
  ş: "s",
  ü: "u",
  Ç: "c",
  Ğ: "g",
  Ö: "o",
  Ş: "s",
  Ü: "u",
};

function checkMaxLength(maxLength: number): void {
  if (!(maxLength >= 1)) {
    throw new RangeError("maxLength must be at least 1");
  }
}

function baseSlug(title: string): string {
  const folded = title
    .replace(/[çğıİöşüÇĞÖŞÜ]/g, (ch: string) => TR_MAP[ch] ?? ch)
    .toLowerCase();
  return folded.replace(/[^a-z0-9]+/g, "-").replace(/^-+/, "").replace(/-+$/, "");
}

function truncateByWords(slug: string, maxLength: number): string {
  if (slug.length <= maxLength) {
    return slug;
  }
  const words = slug.split("-");
  const first = words[0] ?? "";
  if (first.length > maxLength) {
    return first.slice(0, maxLength);
  }
  let acc = first;
  for (let i = 1; i < words.length; i++) {
    const word = words[i] ?? "";
    if (acc.length + 1 + word.length <= maxLength) {
      acc = acc + "-" + word;
    } else {
      break;
    }
  }
  return acc;
}

export function slugify(title: string, maxLength = 60): string {
  checkMaxLength(maxLength);
  const slug = baseSlug(title);
  const truncated = truncateByWords(slug, maxLength);
  if (truncated.length === 0) {
    return "yazi";
  }
  return truncated;
}

export function uniqueSlug(
  title: string,
  taken: Iterable<string>,
  maxLength = 60,
): string {
  checkMaxLength(maxLength);
  const takenSet = new Set<string>(taken);
  const base = slugify(title, maxLength);
  if (!takenSet.has(base)) {
    return base;
  }
  for (let n = 2; ; n++) {
    const suffix = "-" + String(n);
    if (suffix.length >= maxLength) {
      throw new RangeError("no candidate slug fits maxLength");
    }
    const root = slugify(title, maxLength - suffix.length);
    const candidate = root + suffix;
    if (!takenSet.has(candidate)) {
      return candidate;
    }
  }
}
