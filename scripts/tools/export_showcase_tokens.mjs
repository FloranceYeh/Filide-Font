#!/usr/bin/env node
/**
 * Generate data/showcase_tokens.json directly from filide-font-specimen.html's
 * live tokenizeLine engine (including all short ligatures and infinite chains).
 */
import fs from "node:fs";
import path from "node:path";
import vm from "node:vm";
import { fileURLToPath } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(__dirname, "..");

const htmlPath = path.join(ROOT, "filide-font-specimen.html");
const outPath = path.join(ROOT, "dist", "showcase_tokens.json");

const html = fs.readFileSync(htmlPath, "utf8");
const lines = html.split("\n");
const startIdx = lines.findIndex((l) => l.includes("const GLYPHS ="));
const endIdx = lines.findIndex((l) => l.includes("function renderLigatureGrid()"));
const js = lines.slice(startIdx, endIdx).join("\n") + "\n;globalThis.__G = GLYPHS; globalThis.__L = LIGATURES;";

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

const GLYPHS = sandbox.__G;
const LIGATURES = sandbox.__L;

function tokenizeToItems(text, color = "#f8fafc") {
  const toks = sandbox.tokenizeLine(text);
  const items = [];
  let x = 0;
  for (const t of toks) {
    if (t.type === "dyn") {
      items.push({ d: t.data.d || "", dots: t.data.dots || [], x, w: t.data.w, color });
      x += t.data.w;
    } else if (t.type === "lig") {
      const key = t.val || t.seq || t.text || t.key || "";
      const ld = (t.data) || LIGATURES[key];
      const w = (ld && ld.w) || (ld && ld.len ? ld.len * 12 : key.length * 12);
      items.push({ d: (ld && ld.d) || "", dots: (ld && ld.dots) || [], x, w, color });
      x += w;
    } else {
      const ch = t.ch ?? t.val ?? "";
      const gd = GLYPHS[ch] || { d: "", dots: [] };
      items.push({ d: gd.d || "", dots: gd.dots || [], x, w: 12, color });
      x += 12;
    }
  }
  return { w: x, items };
}

function tokenizeColoredLine(segments) {
  let x = 0;
  const items = [];
  for (const [text, color] of segments) {
    const res = tokenizeToItems(text, color);
    for (const it of res.items) {
      items.push({ ...it, x: it.x + x });
    }
    x += res.w;
  }
  return { w: x, items };
}

const TOKEN_KEYS = [
  "Filide Font", "----->", "=====>", "<=<", "~@~", "=/-", "-||-", "!==",
  "->", "<--", "==>", "<=>", ">=>", "==<", "==<<", ">==", "==>>",
  "~|~", "=||=", "-|=", "_/-", "~>", "~~>", "~~@~~", "-@-", "=@=",
  "===", "<=", ">=", "::=", "####", "#(", "(#", "#)", "()", "[]", ":>",
];

const tokens = {};
for (const k of TOKEN_KEYS) {
  tokens[k] = tokenizeToItems(k);
}

const codeLines = [
  tokenizeColoredLine([["// ### Filide Font Ligatures & Chaining ---->", "#64748b"]]),
  tokenizeColoredLine([
    ["const ", "#c084fc"], ["render ", "#38bdf8"], ["= ", "#94a3b8"], ["(", "#e2e8f0"],
    ["x", "#f8fafc"], [": ", "#94a3b8"], ["any", "#fbbf24"], [") ", "#e2e8f0"],
    ["=> ", "#a78bfa"], ["{", "#e2e8f0"],
  ]),
  tokenizeColoredLine([
    ["  if ", "#c084fc"], ["(", "#e2e8f0"], ["x ", "#f8fafc"], ["!== ", "#f472b6"],
    ["null ", "#fbbf24"], ["&& ", "#38bdf8"], ["x ", "#f8fafc"], [">= ", "#34d399"],
    ["0", "#34d399"], [") ", "#e2e8f0"], ["{", "#e2e8f0"],
  ]),
  tokenizeColoredLine([
    ["    return ", "#c084fc"], ["x ", "#f8fafc"], ["|> ", "#818cf8"],
    ["normalize ", "#38bdf8"], ["~~> ", "#34d399"], ["format", "#38bdf8"], [";", "#94a3b8"],
  ]),
  tokenizeColoredLine([["  }", "#e2e8f0"]]),
  tokenizeColoredLine([
    ["  return ", "#c084fc"], ["fallback ", "#f8fafc"], ["?? ", "#fbbf24"],
    ["0", "#34d399"], [";", "#94a3b8"],
  ]),
  tokenizeColoredLine([["};", "#e2e8f0"]]),
  tokenizeColoredLine([]),
  tokenizeColoredLine([
    ["// Flow:  start ", "#64748b"], ["-----> ", "#38bdf8"], ["mid ", "#f8fafc"],
    ["=====> ", "#a78bfa"], ["end", "#f8fafc"],
  ]),
  tokenizeColoredLine([
    ["// Mixed: ", "#64748b"], ["=/-  -|=  <=<  >=>  ", "#64748b"],
    ["~@~  ", "#34d399"], ["#(  :> ", "#34d399"],
  ]),
  tokenizeColoredLine([
    ["<|-- ", "#64748b"], ["TODO:: Check edge case --->", "#64748b"],
  ]),
];

fs.mkdirSync(path.dirname(outPath), { recursive: true });
fs.writeFileSync(outPath, JSON.stringify({ tokens, codeLines }, null, 2));
console.log(`Exported ${TOKEN_KEYS.length} showcase tokens and ${codeLines.length} code lines to dist/showcase_tokens.json`);
