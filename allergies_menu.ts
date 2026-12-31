import { type Registry } from "./children_parents.ts";

export interface AllergyMatch {
  childId: number;
  childName: string;
  allergy: string;
  menuItem: string;
}

// Case-insensitive folding with Turkish rules (İ -> i, I -> ı).
export function foldCase(text: string): string {
  return text.trim().toLocaleLowerCase("tr");
}

export function menuAllergyCheck(registry: Registry, menu: string[]): AllergyMatch[] {
  const results: AllergyMatch[] = [];
  for (const child of registry.data.children) {
    for (const allergy of child.allergies) {
      const key = foldCase(allergy);
      if (key.length === 0) {
        continue;
      }
      for (const item of menu) {
        if (foldCase(item).includes(key)) {
          results.push({
            childId: child.id,
            childName: child.name,
            allergy,
            menuItem: item,
          });
        }
      }
    }
  }
  return results;
}
