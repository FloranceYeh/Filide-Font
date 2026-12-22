#!/usr/bin/env node
/**
 * Extract dynamic chaining engine overrides from filide-font-specimen.html
 * into data/dyn_lig_overrides.json so the compiled TTF matches the HTML preview.
 */
import fs from "node:fs";
import path from "node:path";
import vm from "node:vm";
import { fileURLToPath } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(__dirname, "..");

const htmlPath = path.join(ROOT, "filide-font-specimen.html");
const outPath = path.join(ROOT, "src", "filide_font", "ligatures", "dyn_overrides.json");

const html = fs.readFileSync(htmlPath, "utf8");
const lines = html.split("\n");
const startIdx = lines.findIndex((l) => l.includes("const GLYPHS ="));
const endIdx = lines.findIndex((l) => l.includes("function renderLigatureGrid()"));
const js = lines.slice(startIdx, endIdx).join("\n") + "\n;globalThis.__LIGS = LIGATURES;";

const sandbox = {
  Math, Object, Array, String, Number, RegExp, console,
  document: {
    getElementById: () => ({
      value: "",
      textContent: "",
      addEventListener: () => {},
      innerHTML: "",
      classList: { add() {}, remove() {}, toggle() {} },
    }),
    querySelectorAll: () => [],
  },
};
vm.createContext(sandbox);
vm.runInContext(js, sandbox);

const ligs = sandbox.__LIGS;
const overrides = {};
for (const [seq] of Object.entries(ligs)) {
  const toks = sandbox.tokenizeLine(seq);
  if (toks.length === 1 && toks[0].type === "dyn") {
    overrides[seq] = toks[0].data;
  }
}

fs.mkdirSync(path.dirname(outPath), { recursive: true });
fs.writeFileSync(outPath, JSON.stringify(overrides, null, 2));
console.log(`Synced ${Object.keys(overrides).length} / ${Object.keys(ligs).length} dynamic ligature overrides.`);
