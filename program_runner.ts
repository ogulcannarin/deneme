// Starts a program the way a person does (node <file>.ts) and checks what it shows. Used by the program tests.
import { spawnSync } from "node:child_process";
import { mkdtempSync, mkdirSync, writeFileSync, readdirSync, readFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join, relative } from "node:path";
import { fileURLToPath } from "node:url";
import { expect } from "vitest";

type Start = { args?: string[]; stdin?: string; files?: Record<string, string>; exit_code?: number;
               shows?: string[]; hides?: string[]; creates?: Record<string, string[]> };
const here = dirname(fileURLToPath(import.meta.url));
const folders = new Map<string, string>();

function today(text: string): string {
  return text.replaceAll("{today}", new Date().toISOString().slice(0, 10));
}

export function runProgram(file: string, start: Start): void {
  const test = expect.getState().currentTestName ?? "";
  if (!folders.has(test)) folders.set(test, mkdtempSync(join(tmpdir(), "program-")));
  const folder = folders.get(test)!;
  for (const [name, text] of Object.entries(start.files ?? {})) {
    mkdirSync(dirname(join(folder, name)), { recursive: true });
    writeFileSync(join(folder, name), text);
  }
  const done = spawnSync(process.execPath, [join(here, file), ...(start.args ?? [])],
                         { cwd: folder, input: start.stdin ?? "", encoding: "utf8", timeout: 5000 });
  const shown = (done.stdout ?? "") + (done.stderr ?? "");
  // an exit code the test leaves out: a normal end, or the program's own refusal (2) with the text the test states
  const refused = start.exit_code === undefined && done.status === 2 && (start.shows ?? []).length > 0;
  expect(done.status, shown).toBe(refused ? 2 : start.exit_code ?? 0);
  // an error nobody handled also ends with 1; Node then shows its version
  if (start.exit_code) expect(shown).not.toMatch(/^Node\.js v\d/m);
  for (const text of start.shows ?? []) expect(shown).toContain(today(text));
  for (const text of start.hides ?? []) expect(shown).not.toContain(today(text));
  const left = new Map<string, string>();
  (function walk(dir: string) {
    for (const e of readdirSync(dir, { withFileTypes: true })) {
      const full = join(dir, e.name);
      if (e.isDirectory()) walk(full); else left.set(relative(folder, full), readFileSync(full, "utf8"));
    }
  })(folder);
  for (const [name, texts] of Object.entries(start.creates ?? {})) {
    expect(left.has(name), `${name} is not there`).toBe(true);
    for (const text of texts) expect(left.get(name)).toContain(today(text));
  }
}
