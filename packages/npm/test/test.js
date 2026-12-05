import assert from "node:assert";
import { naturalisations, table, TABLES } from "../src/index.js";
assert.strictEqual(naturalisations({ jahr: 2025, gebiet: "Österreich mit Ausland" }), 25095);
assert.strictEqual(naturalisations({ gebiet: "Wien" }).length, 80);
for (const t of TABLES) assert.ok(table(t).length > 0, t);
console.log("ok");
