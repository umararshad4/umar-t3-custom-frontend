import { readFileSync, writeFileSync } from "node:fs";

const json = new URL("fluid-motion.json", import.meta.url);
const theme = JSON.parse(readFileSync(json, "utf8"));
const css = readFileSync(new URL("fluid-motion.css", import.meta.url), "utf8");

if (process.argv.includes("--check")) {
  if (theme.css !== css) throw new Error("Theme CSS changed. Run node theme/sync.mjs");
} else {
  writeFileSync(json, JSON.stringify({ ...theme, css }, null, 2) + "\n");
}
