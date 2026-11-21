import { existsSync, readFileSync } from "node:fs";
import { join } from "node:path";
import { describe, expect, it } from "vitest";

// g7 done-when, "same look as the record": the colour tokens are the record's file byte for
// byte, base.css is the record's shared prefix, and this site's own CSS defines no colour of its own.

const here = (f: string) => join(import.meta.dirname, "..", "styles", f);
const record = process.env.RECORD_SITE ?? join(process.env.HOME ?? "", "energy-forecasting", "site");

// The record may append page-only rules (e.g. the scoreboard's .sb-*) after the shared base.css.
// Our file must be the start of theirs, and what they appended must define no token.
export function pageOnlyProblem(ours: string, theirs: string): string | null {
  if (!theirs.startsWith(ours)) {
    return "base.css differs from the start of the record's: a shared rule changed on one side (the record may only append rules after the shared ones)";
  }
  const extra = theirs.slice(ours.length);
  if (/:root\b/.test(extra) || /--[\w-]+\s*:/.test(extra)) {
    return "the record's page-only rules define a :root or a -- token; tokens belong in tokens.css, which is byte for byte";
  }
  return null;
}

describe("page-only rules after the shared prefix", () => {
  const ours = ".a{color:var(--text)}\n";
  it("accepts an identical file and an appended page rule that only uses tokens", () => {
    expect(pageOnlyProblem(ours, ours)).toBeNull();
    expect(pageOnlyProblem(ours, ours + "\n.x{color:var(--state-miss)}")).toBeNull();
  });
  it("refuses an appended token definition", () => {
    expect(pageOnlyProblem(ours, ours + ":root{--text:#000}")).toMatch(/token/);
    expect(pageOnlyProblem(ours, ours + ".y{--text: #000}")).toMatch(/token/);
  });
  it("refuses a change inside the shared part", () => {
    expect(pageOnlyProblem(ours, ".a{color:red}\n.x{}")).toMatch(/differs/);
  });
});

describe("same look as the record", () => {
  const theirs = (f: string) => join(record, "styles", f);

  it.skipIf(!existsSync(theirs("tokens.css")))("tokens.css is the record's, byte for byte", () => {
    expect(readFileSync(here("tokens.css"), "utf8")).toBe(readFileSync(theirs("tokens.css"), "utf8"));
  });

  it.skipIf(!existsSync(theirs("base.css")))("base.css is the record's shared prefix", () => {
    const problem = pageOnlyProblem(readFileSync(here("base.css"), "utf8"), readFileSync(theirs("base.css"), "utf8"));
    expect(problem).toBeNull();
  });

  it("ie.css uses only tokens for colour", () => {
    const css = readFileSync(here("ie.css"), "utf8");
    expect(css.match(/#[0-9a-f]{3,8}\b|rgb\(|hsl\(/gi) ?? []).toEqual([]);
  });
});
