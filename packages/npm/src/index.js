import { readFileSync } from "node:fs";

export const HOMEPAGE = "https://integrationspruefung.at/";
export const TABLES = ["einbuergerungen_1946_2025_bundesland", "einbuergerungen_2025_rechtsgrund_bundesland", "einbuergerungen_2025_staatsangehoerigkeit_bundesland", "einbuergerungen_58c_staatsangehoerigkeit_2021_2025", "einbuergerungen_alter_geschlecht_2014_2025", "einbuergerungen_inland_merkmale_2014_2025", "einbuergerungen_quartal_2002_2026_bundesland", "einbuergerungen_rechtsgrund_2014_2025", "einbuergerungen_staatsangehoerigkeit_2014_2025", "einbuergerungsrate_1991_2025_bundesland", "oeif_integrationspruefung_antritte_2017_2023q1_bundesland", "oeif_integrationspruefung_erfolgsquote_2023_2025", "quellen", "regeln_staatsbuergerschaftstest_integrationspruefung"];
const MAIN = "einbuergerungen_1946_2025_bundesland";
const cache = new Map();

function parseCsv(text) {
  const rows = []; let row = []; let field = ""; let q = false;
  for (let i = 0; i < text.length; i++) {
    const c = text[i];
    if (q) {
      if (c === '"') { if (text[i + 1] === '"') { field += '"'; i++; } else q = false; }
      else field += c;
    } else if (c === '"') q = true;
    else if (c === ",") { row.push(field); field = ""; }
    else if (c === "\n") { row.push(field); rows.push(row); row = []; field = ""; }
    else if (c !== "\r") field += c;
  }
  if (field !== "" || row.length) { row.push(field); rows.push(row); }
  const [head, ...body] = rows;
  return body.map(r => Object.fromEntries(head.map((h, k) => [h, r[k] ?? ""])));
}

export function rawCsv(name) {
  if (name.endsWith(".csv")) name = name.slice(0, -4);
  if (!TABLES.includes(name)) throw new Error(`unknown table: ${name} (see TABLES)`);
  return readFileSync(new URL(`../data/${name}.csv`, import.meta.url), "utf8");
}

export function table(name) {
  if (name.endsWith(".csv")) name = name.slice(0, -4);
  if (!cache.has(name)) cache.set(name, parseCsv(rawCsv(name)));
  return cache.get(name).map(r => ({ ...r }));
}

export function naturalisations({ jahr, gebiet } = {}) {
  const rows = table(MAIN).filter(r => (jahr === undefined || r.jahr === String(jahr)) && (gebiet === undefined || r.gebiet === gebiet));
  if (jahr !== undefined && gebiet !== undefined) return rows.length && rows[0].einbuergerungen ? Number(rows[0].einbuergerungen) : null;
  return rows;
}
