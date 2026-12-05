#!/usr/bin/env python3
"""Write the language packages (Python, npm, Rust, Ruby, PHP) for the AT dataset.
Run from the dataset folder: python3 packages/scripts/write_packages.py
All packages bundle the CSV files from data/ unchanged."""
import json, os, shutil, glob

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
PKG = os.path.join(ROOT, 'packages')
meta = json.load(open(os.path.join(ROOT, 'metadata.json'), encoding='utf-8'))
VERSION = '1.0.0'
HOME = 'https://integrationspruefung.at/'
REPO = 'https://github.com/nesravomigarbi/integrationspruefung-oesterreich-2026'
PHPREPO = 'https://github.com/nesravomigarbi/integrationspruefung-oesterreich-php'
TITLE = meta['title']
SUMMARY = 'Austrian naturalisation statistics (Statistik Austria, 1946-2026), ÖIF integration exam A2/B1 pass rates and Staatsbürgerschaftstest rules as CSV.'
CSVS = sorted(os.path.basename(p) for p in glob.glob(os.path.join(ROOT, 'data', '*.csv')))
TABLES = [c[:-4] for c in CSVS]
LICENSE_TXT = open(os.path.join(ROOT, 'LICENSE'), encoding='utf-8').read()
CITATION = open(os.path.join(ROOT, 'CITATION.cff'), encoding='utf-8').read()
MAIN = 'einbuergerungen_1946_2025_bundesland'

def w(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'w', encoding='utf-8').write(text)

def copy_data(dest):
    os.makedirs(dest, exist_ok=True)
    for c in CSVS:
        shutil.copyfile(os.path.join(ROOT, 'data', c), os.path.join(dest, c))

USAGE = {
 'python': ('pip install integrationspruefung-oesterreich', '''```python
import integrationspruefung_oesterreich as io_at

rows = io_at.naturalisations(gebiet="Wien")          # Wien, 1946-2025
print(io_at.naturalisations(jahr=2025, gebiet="Österreich mit Ausland"))   # 25095
b1 = io_at.table("oeif_integrationspruefung_erfolgsquote_2023_2025")       # any CSV as a list of dicts
print(io_at.TABLES)
```'''),
 'npm': ('npm install integrationspruefung-oesterreich', '''```js
import { naturalisations, table, TABLES } from "integrationspruefung-oesterreich";

console.log(naturalisations({ jahr: 2025, gebiet: "Österreich mit Ausland" })); // 25095
const wien = naturalisations({ gebiet: "Wien" });                              // rows 1946-2025
const b1 = table("oeif_integrationspruefung_erfolgsquote_2023_2025");          // any CSV as an array of objects
```'''),
 'rust': ('cargo add integrationspruefung-oesterreich', '''```rust
use integrationspruefung_oesterreich as io_at;

fn main() {
    let rows = io_at::table("einbuergerungen_1946_2025_bundesland").unwrap();
    let total_2025 = rows.iter()
        .find(|r| r["jahr"] == "2025" && r["gebiet"] == "Österreich mit Ausland")
        .map(|r| r["einbuergerungen"].clone());
    assert_eq!(total_2025.as_deref(), Some("25095"));
    let csv: &str = io_at::raw_csv("oeif_integrationspruefung_erfolgsquote_2023_2025").unwrap();
    println!("{} tables, {} bytes", io_at::TABLES.len(), csv.len());
}
```'''),
 'ruby': ('gem install integrationspruefung_oesterreich', '''```ruby
require "integrationspruefung_oesterreich"

IntegrationspruefungOesterreich.naturalisations(jahr: 2025, gebiet: "Österreich mit Ausland") # => 25095
IntegrationspruefungOesterreich.naturalisations(gebiet: "Wien")                              # rows 1946-2025
IntegrationspruefungOesterreich.table("oeif_integrationspruefung_erfolgsquote_2023_2025")    # any CSV as an array of hashes
```'''),
 'php': ('composer require nesravomigarbi/integrationspruefung-oesterreich', '''```php
use NesraVomigarbi\\IntegrationspruefungOesterreich\\Dataset;

Dataset::naturalisations(2025, 'Österreich mit Ausland');   // 25095
Dataset::table('oeif_integrationspruefung_erfolgsquote_2023_2025'); // any CSV as an array of rows
```'''),
}

def readme(lang):
    inst, use = USAGE[lang]
    tables = '\n'.join(f'- `{t}`' for t in TABLES)
    repo = PHPREPO if lang == 'php' else REPO
    return f'''# integrationspruefung-oesterreich

Data package from **[Integrationsprüfung (integrationspruefung.at)]({HOME})**, an independent site that explains the ÖIF Integrationsprüfung A2/B1 and the Austrian Staatsbürgerschaftstest and has free practice tests. {SUMMARY}

Interactive practice tool built on this dataset: [Integrationsprüfung]({HOME})

Data package for the dataset *{TITLE}* (version {VERSION}).

- **Source repository:** {REPO}
- **License:** CC BY 4.0 (see `LICENSE`)

It bundles Statistik Austria naturalisation tables (every year since 1946 by Bundesland, the naturalisation rate since 1991, quarters to Q3 2026, legal basis, former nationality, age and sex, § 58c cases), ÖIF integration exam A2 and B1 attempts and passes 2017–2023 by Bundesland and the official pass rates 2023–2025 (parliamentary answers 14962/AB and 5212/AB), and the rules of the Staatsbürgerschaftstest (StbP-V) and the StbG.

## Install

```bash
{inst}
```

## Usage

{use}

`table(name)` returns any bundled CSV; every value is a string exactly as in the CSV files. `naturalisations()` reads `{MAIN}`: without `jahr` it returns rows, with `jahr` and `gebiet` it returns one number.

## Tables

{tables}

Column descriptions and sources are in the [dataset README]({REPO}#readme).

## Sources

STATISTIK AUSTRIA, Statistik der Einbürgerungen (neu_Einbuergerungen.ods, press releases of 18 Feb 2026 and 11 Nov 2026); Anfragebeantwortungen 14962/AB (XXVII. GP) and 5212/AB (XXVIII. GP); Staatsbürgerschaftsprüfungs-Verordnung and Staatsbürgerschaftsgesetz 1985 (RIS); ÖIF Prüfungsordnung A2–B1 01/2024. The package is independent and not affiliated with any Austrian authority.

## Citation

> {meta['suggested_citation']}

Interactive practice tool built on this dataset: [Integrationsprüfung]({HOME})
'''

# ---------------------------------------------------------------- Python (repo root)
def python(dest):
    w(os.path.join(dest, 'pyproject.toml'), f'''[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[project]
name = "integrationspruefung-oesterreich"
version = "{VERSION}"
description = "{SUMMARY}"
readme = "PACKAGE_README.md"
license = "CC-BY-4.0"
license-files = ["LICENSE"]
authors = [{{ name = "Nesra Vomigarbi" }}]
maintainers = [{{ name = "Nesra Vomigarbi" }}]
keywords = ["Staatsbürgerschaftstest", "Integrationsprüfung", "ÖIF", "Einbürgerung", "Austria", "Österreich", "naturalisation", "citizenship", "Statistik Austria", "open data", "dataset"]
classifiers = [
  "Development Status :: 5 - Production/Stable",
  "Intended Audience :: Education",
  "Intended Audience :: Science/Research",
  "Natural Language :: German",
  "Programming Language :: Python :: 3",
  "Topic :: Education",
  "Topic :: Sociology",
  "Typing :: Typed",
]
requires-python = ">=3.9"
dependencies = []

[project.urls]
Homepage = "{HOME}"
Repository = "{REPO}"
Documentation = "{REPO}#readme"
"Bug Tracker" = "{REPO}/issues"

[tool.hatch.build.targets.sdist]
include = ["src/integrationspruefung_oesterreich", "data/*.csv", "tests", "PACKAGE_README.md", "LICENSE", "CITATION.cff"]

[tool.hatch.build.targets.wheel]
packages = ["src/integrationspruefung_oesterreich"]

[tool.hatch.build.targets.wheel.force-include]
"data" = "integrationspruefung_oesterreich/data"
''')
    w(os.path.join(dest, 'PACKAGE_README.md'), readme('python'))
    w(os.path.join(dest, 'src/integrationspruefung_oesterreich/py.typed'), '')
    w(os.path.join(dest, 'src/integrationspruefung_oesterreich/__init__.py'), f'''"""{SUMMARY}"""

from __future__ import annotations

import csv
import io
from functools import lru_cache
from importlib.resources import files
from pathlib import Path
from typing import Dict, List, Optional, Union

__version__ = "{VERSION}"
__author__ = "Nesra Vomigarbi"
HOMEPAGE = "{HOME}"
TABLES = {json.dumps(TABLES, ensure_ascii=False)}
MAIN_TABLE = "{MAIN}"

Row = Dict[str, str]


def _read_text(name: str) -> str:
    resource = files("integrationspruefung_oesterreich").joinpath("data", name + ".csv")
    if resource.is_file():
        return resource.read_text(encoding="utf-8")
    return (Path(__file__).resolve().parents[2] / "data" / (name + ".csv")).read_text(encoding="utf-8")


def raw_csv(name: str) -> str:
    """Return one bundled CSV file as text."""
    if name.endswith(".csv"):
        name = name[:-4]
    if name not in TABLES:
        raise KeyError(f"unknown table: {{name}} (see TABLES)")
    return _read_text(name)


@lru_cache(maxsize=None)
def _table(name: str) -> tuple:
    return tuple(csv.DictReader(io.StringIO(raw_csv(name))))


def table(name: str) -> List[Row]:
    """Return one bundled CSV file as a list of dicts (all values are strings)."""
    return [dict(r) for r in _table(name[:-4] if name.endswith(".csv") else name)]


def naturalisations(jahr: Optional[int] = None, gebiet: Optional[str] = None) -> Union[List[Row], Optional[int]]:
    """Naturalisations per year (Statistik Austria, 1946-2025).
    With jahr and gebiet: one number (or None). Otherwise: the matching rows."""
    rows = [r for r in table(MAIN_TABLE)
            if (jahr is None or r["jahr"] == str(jahr)) and (gebiet is None or r["gebiet"] == gebiet)]
    if jahr is not None and gebiet is not None:
        return int(rows[0]["einbuergerungen"]) if rows and rows[0]["einbuergerungen"] else None
    return rows


__all__ = ["HOMEPAGE", "TABLES", "raw_csv", "table", "naturalisations"]
''')
    w(os.path.join(dest, 'tests/test_dataset.py'), '''import integrationspruefung_oesterreich as io_at


def test_counts():
    assert io_at.naturalisations(2025, "Österreich mit Ausland") == 25095
    assert io_at.naturalisations(1946, "Wien") == 28409
    assert len(io_at.naturalisations(gebiet="Wien")) == 80
    for name in io_at.TABLES:
        assert io_at.table(name)
''')
    w(os.path.join(dest, '.github/workflows/publish-pypi.yml'), '''name: Publish to PyPI

on:
  workflow_dispatch:

jobs:
  pypi:
    runs-on: ubuntu-latest
    environment: pypi
    permissions:
      id-token: write
      contents: read
    steps:
      - name: Checkout
        uses: actions/checkout@v4

      - name: Set up Python 3.12
        uses: actions/setup-python@v5
        with:
          python-version: "3.12"

      - name: Build
        run: |
          python -m pip install build
          python -m build

      - name: Publish to PyPI
        uses: pypa/gh-action-pypi-publish@release/v1
        with:
          packages-dir: dist/
''')

# ---------------------------------------------------------------- npm
def npm(d):
    copy_data(os.path.join(d, 'data'))
    w(os.path.join(d, 'LICENSE'), LICENSE_TXT); w(os.path.join(d, 'CITATION.cff'), CITATION)
    w(os.path.join(d, 'README.md'), readme('npm'))
    w(os.path.join(d, 'package.json'), json.dumps({
        'name': 'integrationspruefung-oesterreich', 'version': VERSION, 'description': SUMMARY,
        'type': 'module', 'main': './src/index.js', 'types': './types/index.d.ts',
        'exports': {'.': {'types': './types/index.d.ts', 'import': './src/index.js'}},
        'files': ['src', 'types', 'data', 'LICENSE', 'CITATION.cff', 'README.md'],
        'scripts': {'test': 'node test/test.js'},
        'keywords': ['staatsbuergerschaftstest', 'integrationspruefung', 'oeif', 'austria', 'oesterreich', 'naturalisation', 'citizenship', 'statistik-austria', 'open-data', 'dataset'],
        'homepage': HOME, 'license': 'CC-BY-4.0', 'author': 'Nesra Vomigarbi',
        'repository': {'type': 'git', 'url': 'git+' + REPO + '.git', 'directory': 'packages/npm'},
        'bugs': {'url': REPO + '/issues'}, 'engines': {'node': '>=16'}}, ensure_ascii=False, indent=2) + '\n')
    w(os.path.join(d, 'src/index.js'), f'''import {{ readFileSync }} from "node:fs";

export const HOMEPAGE = "{HOME}";
export const TABLES = {json.dumps(TABLES, ensure_ascii=False)};
const MAIN = "{MAIN}";
const cache = new Map();

function parseCsv(text) {{
  const rows = []; let row = []; let field = ""; let q = false;
  for (let i = 0; i < text.length; i++) {{
    const c = text[i];
    if (q) {{
      if (c === '"') {{ if (text[i + 1] === '"') {{ field += '"'; i++; }} else q = false; }}
      else field += c;
    }} else if (c === '"') q = true;
    else if (c === ",") {{ row.push(field); field = ""; }}
    else if (c === "\\n") {{ row.push(field); rows.push(row); row = []; field = ""; }}
    else if (c !== "\\r") field += c;
  }}
  if (field !== "" || row.length) {{ row.push(field); rows.push(row); }}
  const [head, ...body] = rows;
  return body.map(r => Object.fromEntries(head.map((h, k) => [h, r[k] ?? ""])));
}}

export function rawCsv(name) {{
  if (name.endsWith(".csv")) name = name.slice(0, -4);
  if (!TABLES.includes(name)) throw new Error(`unknown table: ${{name}} (see TABLES)`);
  return readFileSync(new URL(`../data/${{name}}.csv`, import.meta.url), "utf8");
}}

export function table(name) {{
  if (name.endsWith(".csv")) name = name.slice(0, -4);
  if (!cache.has(name)) cache.set(name, parseCsv(rawCsv(name)));
  return cache.get(name).map(r => ({{ ...r }}));
}}

export function naturalisations({{ jahr, gebiet }} = {{}}) {{
  const rows = table(MAIN).filter(r => (jahr === undefined || r.jahr === String(jahr)) && (gebiet === undefined || r.gebiet === gebiet));
  if (jahr !== undefined && gebiet !== undefined) return rows.length && rows[0].einbuergerungen ? Number(rows[0].einbuergerungen) : null;
  return rows;
}}
''')
    w(os.path.join(d, 'types/index.d.ts'), '''export type Row = Record<string, string>;
export declare const HOMEPAGE: string;
export declare const TABLES: string[];
export declare function rawCsv(name: string): string;
export declare function table(name: string): Row[];
export declare function naturalisations(opts: { jahr: number; gebiet: string }): number | null;
export declare function naturalisations(opts?: { jahr?: number; gebiet?: string }): Row[];
''')
    w(os.path.join(d, 'test/test.js'), '''import assert from "node:assert";
import { naturalisations, table, TABLES } from "../src/index.js";
assert.strictEqual(naturalisations({ jahr: 2025, gebiet: "Österreich mit Ausland" }), 25095);
assert.strictEqual(naturalisations({ gebiet: "Wien" }).length, 80);
for (const t of TABLES) assert.ok(table(t).length > 0, t);
console.log("ok");
''')

# ---------------------------------------------------------------- Rust
def rust(d):
    copy_data(os.path.join(d, 'data'))
    w(os.path.join(d, 'LICENSE'), LICENSE_TXT); w(os.path.join(d, 'CITATION.cff'), CITATION)
    w(os.path.join(d, 'README.md'), readme('rust'))
    w(os.path.join(d, 'Cargo.toml'), f'''[package]
name = "integrationspruefung-oesterreich"
version = "{VERSION}"
edition = "2021"
description = "Austrian naturalisation statistics (Statistik Austria 1946-2026), OeIF integration exam pass rates and Staatsbuergerschaftstest rules as CSV"
license = "CC-BY-4.0"
authors = ["Nesra Vomigarbi"]
homepage = "{HOME}"
repository = "{REPO}"
documentation = "{REPO}#readme"
readme = "README.md"
keywords = ["austria", "citizenship", "naturalisation", "dataset", "statistics"]
categories = ["science"]
include = ["src/**", "data/*.csv", "README.md", "LICENSE", "CITATION.cff", "Cargo.toml"]

[dependencies]
''')
    entries = '\n'.join(f'    ("{t}", include_str!("../data/{t}.csv")),' for t in TABLES)
    w(os.path.join(d, 'src/lib.rs'), f'''//! {SUMMARY}
//!
//! Homepage: <{HOME}>
use std::collections::HashMap;

pub const HOMEPAGE: &str = "{HOME}";
pub const VERSION: &str = "{VERSION}";

const DATA: &[(&str, &str)] = &[
{entries}
];

/// Names of all bundled tables.
pub const TABLES: &[&str] = &[{', '.join(f'"{t}"' for t in TABLES)}];

/// One bundled CSV file as text.
pub fn raw_csv(name: &str) -> Option<&'static str> {{
    let name = name.strip_suffix(".csv").unwrap_or(name);
    DATA.iter().find(|(n, _)| *n == name).map(|(_, c)| *c)
}}

fn parse(text: &str) -> Vec<Vec<String>> {{
    let mut rows = Vec::new();
    let mut row = Vec::new();
    let mut field = String::new();
    let mut q = false;
    let mut it = text.chars().peekable();
    while let Some(c) = it.next() {{
        if q {{
            if c == '"' {{
                if it.peek() == Some(&'"') {{ field.push('"'); it.next(); }} else {{ q = false; }}
            }} else {{ field.push(c); }}
        }} else if c == '"' {{ q = true; }}
        else if c == ',' {{ row.push(std::mem::take(&mut field)); }}
        else if c == '\\n' {{ row.push(std::mem::take(&mut field)); rows.push(std::mem::take(&mut row)); }}
        else if c != '\\r' {{ field.push(c); }}
    }}
    if !field.is_empty() || !row.is_empty() {{ row.push(field); rows.push(row); }}
    rows
}}

/// One bundled CSV file as rows of column name -> value.
pub fn table(name: &str) -> Option<Vec<HashMap<String, String>>> {{
    let rows = parse(raw_csv(name)?);
    let (head, body) = rows.split_first()?;
    Some(body.iter().map(|r| head.iter().cloned().zip(r.iter().cloned()).collect()).collect())
}}

#[cfg(test)]
mod tests {{
    use super::*;
    #[test]
    fn counts() {{
        for t in TABLES {{ assert!(!table(t).unwrap().is_empty()); }}
        let rows = table("{MAIN}").unwrap();
        assert!(rows.iter().any(|r| r["jahr"] == "2025" && r["gebiet"] == "Österreich mit Ausland" && r["einbuergerungen"] == "25095"));
    }}
}}
''')

# ---------------------------------------------------------------- Ruby
def ruby(d):
    copy_data(os.path.join(d, 'data'))
    w(os.path.join(d, 'LICENSE'), LICENSE_TXT); w(os.path.join(d, 'CITATION.cff'), CITATION)
    w(os.path.join(d, 'README.md'), readme('ruby'))
    w(os.path.join(d, 'integrationspruefung_oesterreich.gemspec'), f'''Gem::Specification.new do |s|
  s.name        = "integrationspruefung_oesterreich"
  s.version     = "{VERSION}"
  s.summary     = "{SUMMARY}"
  s.description = "Statistik Austria naturalisation tables 1946-2026, OeIF integration exam A2/B1 attempts and pass rates, and the rules of the Austrian Staatsbuergerschaftstest, bundled as CSV. From integrationspruefung.at."
  s.authors     = ["Nesra Vomigarbi"]
  s.homepage    = "{HOME}"
  s.license     = "CC-BY-4.0"
  s.files       = Dir["lib/**/*.rb", "data/*.csv", "README.md", "LICENSE", "CITATION.cff"]
  s.required_ruby_version = ">= 2.7"
  s.metadata    = {{
    "homepage_uri" => "{HOME}",
    "source_code_uri" => "{REPO}",
    "documentation_uri" => "{REPO}#readme",
    "bug_tracker_uri" => "{REPO}/issues"
  }}
end
''')
    w(os.path.join(d, 'lib/integrationspruefung_oesterreich.rb'), f'''# frozen_string_literal: true
require "csv"

# {SUMMARY}
module IntegrationspruefungOesterreich
  VERSION = "{VERSION}"
  HOMEPAGE = "{HOME}"
  TABLES = {json.dumps(TABLES, ensure_ascii=False)}.freeze
  MAIN_TABLE = "{MAIN}"
  DATA_DIR = File.expand_path("../data", __dir__)

  def self.raw_csv(name)
    name = name.delete_suffix(".csv")
    raise KeyError, "unknown table: #{{name}}" unless TABLES.include?(name)
    File.read(File.join(DATA_DIR, "#{{name}}.csv"), encoding: "UTF-8")
  end

  def self.table(name)
    @cache ||= {{}}
    key = name.delete_suffix(".csv")
    @cache[key] ||= CSV.parse(raw_csv(key), headers: true).map(&:to_h).freeze
    @cache[key].map(&:dup)
  end

  def self.naturalisations(jahr: nil, gebiet: nil)
    rows = table(MAIN_TABLE).select do |r|
      (jahr.nil? || r["jahr"] == jahr.to_s) && (gebiet.nil? || r["gebiet"] == gebiet)
    end
    return rows if jahr.nil? || gebiet.nil?
    v = rows.first && rows.first["einbuergerungen"]
    v.nil? || v.empty? ? nil : v.to_i
  end
end
''')
    w(os.path.join(d, 'test/test_dataset.rb'), '''require_relative "../lib/integrationspruefung_oesterreich"
m = IntegrationspruefungOesterreich
raise "total" unless m.naturalisations(jahr: 2025, gebiet: "Österreich mit Ausland") == 25095
raise "wien" unless m.naturalisations(gebiet: "Wien").size == 80
m::TABLES.each { |t| raise t if m.table(t).empty? }
puts "ok"
''')

# ---------------------------------------------------------------- PHP (separate repo)
def php(d):
    copy_data(os.path.join(d, 'data'))
    w(os.path.join(d, 'LICENSE'), LICENSE_TXT); w(os.path.join(d, 'CITATION.cff'), CITATION)
    w(os.path.join(d, 'README.md'), readme('php'))
    w(os.path.join(d, 'composer.json'), json.dumps({
        'name': 'nesravomigarbi/integrationspruefung-oesterreich', 'description': SUMMARY, 'type': 'library',
        'keywords': ['staatsbuergerschaftstest', 'integrationspruefung', 'oeif', 'austria', 'naturalisation', 'citizenship', 'open-data', 'dataset'],
        'homepage': HOME, 'license': 'CC-BY-4.0', 'authors': [{'name': 'Nesra Vomigarbi', 'homepage': HOME}],
        'support': {'issues': PHPREPO + '/issues', 'source': PHPREPO, 'docs': REPO + '#readme'},
        'require': {'php': '>=7.4'}, 'autoload': {'psr-4': {'NesraVomigarbi\\IntegrationspruefungOesterreich\\': 'src/'}},
        'scripts': {'test': 'php tests/smoke.php'}}, ensure_ascii=False, indent=4) + '\n')
    tl = ', '.join(f"'{t}'" for t in TABLES)
    w(os.path.join(d, 'src/Dataset.php'), f'''<?php
declare(strict_types=1);

namespace NesraVomigarbi\\IntegrationspruefungOesterreich;

use InvalidArgumentException;

/** {SUMMARY} */
final class Dataset
{{
    public const VERSION = '{VERSION}';
    public const HOMEPAGE = '{HOME}';
    public const MAIN_TABLE = '{MAIN}';
    public const TABLES = [{tl}];

    /** @var array<string, list<array<string, string>>> */
    private static array $cache = [];

    public static function rawCsv(string $name): string
    {{
        $name = preg_replace('/\\.csv$/', '', $name);
        if (!in_array($name, self::TABLES, true)) {{
            throw new InvalidArgumentException("unknown table: $name");
        }}
        return (string) file_get_contents(__DIR__ . '/../data/' . $name . '.csv');
    }}

    /** @return list<array<string, string>> */
    public static function table(string $name): array
    {{
        $name = preg_replace('/\\.csv$/', '', $name);
        if (!isset(self::$cache[$name])) {{
            $fh = fopen('php://memory', 'r+');
            fwrite($fh, self::rawCsv($name));
            rewind($fh);
            $head = fgetcsv($fh, 0, ',', '"', '');
            $rows = [];
            while (($r = fgetcsv($fh, 0, ',', '"', '')) !== false) {{
                if ($r === [null]) {{ continue; }}
                $rows[] = array_combine($head, array_pad($r, count($head), ''));
            }}
            fclose($fh);
            self::$cache[$name] = $rows;
        }}
        return self::$cache[$name];
    }}

    /** @return int|null|list<array<string, string>> */
    public static function naturalisations(?int $jahr = null, ?string $gebiet = null)
    {{
        $rows = array_values(array_filter(self::table(self::MAIN_TABLE), static function (array $r) use ($jahr, $gebiet): bool {{
            return ($jahr === null || $r['jahr'] === (string) $jahr) && ($gebiet === null || $r['gebiet'] === $gebiet);
        }}));
        if ($jahr !== null && $gebiet !== null) {{
            return ($rows !== [] && $rows[0]['einbuergerungen'] !== '') ? (int) $rows[0]['einbuergerungen'] : null;
        }}
        return $rows;
    }}
}}
''')
    w(os.path.join(d, 'tests/smoke.php'), '''<?php
require __DIR__ . '/../src/Dataset.php';
use NesraVomigarbi\\IntegrationspruefungOesterreich\\Dataset;
if (Dataset::naturalisations(2025, 'Österreich mit Ausland') !== 25095) exit(1);
if (count(Dataset::naturalisations(null, 'Wien')) !== 80) exit(1);
foreach (Dataset::TABLES as $t) { if (!Dataset::table($t)) exit(1); }
echo "ok\\n";
''')
    w(os.path.join(d, '.gitignore'), 'vendor/\ncomposer.lock\n')

if __name__ == '__main__':
    python(os.path.join(PKG, 'python'))
    npm(os.path.join(PKG, 'npm')); rust(os.path.join(PKG, 'rust')); ruby(os.path.join(PKG, 'ruby')); php(os.path.join(PKG, 'php'))
    print('written', len(TABLES), 'tables')
