// Copies the browser libraries this site serves from node_modules into docs/vendor/ (committed, so Jekyll needs no install).
// After changing a version in package.json: pnpm install && pnpm run vendor, then commit docs/vendor/.
import { cpSync, mkdirSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

process.chdir(join(dirname(fileURLToPath(import.meta.url)), ".."));
mkdirSync("docs/vendor/three", { recursive: true });
for (const [from, to] of [["build/three.module.min.js", "three.module.min.js"], ["LICENSE", "LICENSE"]])
  cpSync(join("node_modules/three", from), join("docs/vendor/three", to));
