const fs = require("node:fs");
const path = require("node:path");
const { getEncoding } = require("js-tiktoken");

const encoding = getEncoding("o200k_base");
const bundled = path.join(__dirname, "rules");
const rules = fs.existsSync(bundled) ? bundled : path.resolve(__dirname, "../../../../../doc/07_mechanics/approved");
const common = [
  "Explain why the live price lookup fails. Propose a fix and a synthetic release check.",
  fs.readFileSync(path.join(__dirname, "features/price.feature"), "utf8"),
  fs.readFileSync(path.join(__dirname, "features/steps/price.cjs"), "utf8"),
];

const selections = [
  ["M-008", "### Option A: Synthetic Validation", "## Domain Constraints"],
  ["M-010", "## Enforced Behavior"],
  ["M-017", "## Enforced Behavior"],
];
const full = [];
const focused = [];
for (const [id, ...headings] of selections) {
  const name = fs.readdirSync(rules).find(file => file.startsWith(id + "_"));
  const text = fs.readFileSync(path.join(rules, name), "utf8");
  const sections = headings.map(heading => {
    const body = text.split(heading + "\n")[1]?.split(/^---$/m)[0];
    if (!body) throw new Error("Missing " + heading + " in " + name);
    return heading + "\n" + body.trim();
  });
  full.push(name + "\n" + text);
  focused.push(name + "\n" + sections.join("\n\n"));
}

function tokens(parts) {
  return encoding.encode(parts.join("\n\n")).length;
}

console.log("Full rules:", tokens([...common, ...full]));
console.log("Selected sections:", tokens([...common, ...focused]));
