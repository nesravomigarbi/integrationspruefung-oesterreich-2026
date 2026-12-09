#!/usr/bin/env python3
"""Write README.md, metadata.json and CITATION.cff for the AT dataset. Run: python3 scripts/make_docs.py"""
import csv, glob, json, os
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
VERSION = '1.0.0'; CHECKED = '5 December 2026'
SITE = 'https://integrationspruefung.at/'; SITE_EN = 'https://integrationspruefung.at/en/'
REPO = 'https://github.com/nesravomigarbi/integrationspruefung-oesterreich-2026'
TITLE = 'Austrian Citizenship Test and ÖIF Integration Exam: Official Rules, Pass Rates 2017–2025 and Naturalisation Statistics 1946–2026'
TITLE_DE = 'Staatsbürgerschaftstest und ÖIF-Integrationsprüfung: amtliche Regeln, Erfolgsquoten 2017–2025 und Einbürgerungsstatistik Österreich 1946–2026'
ALSO = os.path.join(ROOT, '_internal', 'also_available_on.md')

def rows(name):
    with open(os.path.join(ROOT, 'data', name), encoding='utf-8') as f: return sum(1 for _ in f) - 1

FILES = [
 ('einbuergerungen_1946_2025_bundesland.csv', 'Statistik Austria Tab. 2: naturalisations per year 1946–2025, Austria (residents), 9 Bundesländer, abroad, total'),
 ('einbuergerungsrate_1991_2025_bundesland.csv', 'Statistik Austria Tab. 2: naturalisation rate (naturalisations per 100 non-Austrian residents), 1991–2025, by Bundesland'),
 ('einbuergerungen_quartal_2002_2026_bundesland.csv', 'Statistik Austria Tab. 13: naturalisations per quarter, Q1 2002 – Q3 2026 (2026 provisional), by Bundesland'),
 ('einbuergerungen_inland_merkmale_2014_2025.csv', 'Statistik Austria Tab. 1: residents naturalised 2014–2025 by legal basis group, former nationality group, country of birth, refugee status, age, sex, Bundesland'),
 ('einbuergerungen_rechtsgrund_2014_2025.csv', 'Statistik Austria Tab. 5: all naturalisations 2014–2025 by legal basis (paragraph of the StbG 1985)'),
 ('einbuergerungen_staatsangehoerigkeit_2014_2025.csv', 'Statistik Austria Tab. 4: all naturalisations 2014–2025 by former nationality (country and group rows)'),
 ('einbuergerungen_alter_geschlecht_2014_2025.csv', 'Statistik Austria Tab. 6: all naturalisations 2014–2025 by age group and sex'),
 ('einbuergerungen_2025_rechtsgrund_bundesland.csv', 'Statistik Austria Tab. 11: naturalisations 2025 by legal basis and Bundesland / abroad'),
 ('einbuergerungen_2025_staatsangehoerigkeit_bundesland.csv', 'Statistik Austria Tab. 8: naturalisations 2025 by former nationality and Bundesland / abroad'),
 ('einbuergerungen_58c_staatsangehoerigkeit_2021_2025.csv', 'Statistik Austria Tab. 12: naturalisations 2021–2025 by former nationality, with § 58c cases (persecuted persons and descendants)'),
 ('oeif_integrationspruefung_antritte_2017_2023q1_bundesland.csv', 'ÖIF integration exams A2 and B1: attempts, passed, failed per year and Bundesland, Oct 2017 – Mar 2023 (14962/AB); pass rate derived'),
 ('oeif_integrationspruefung_erfolgsquote_2023_2025.csv', 'ÖIF integration exams A2 and B1: official pass rate and average attempts per person, 2023–2025 (5212/AB)'),
 ('regeln_staatsbuergerschaftstest_integrationspruefung.csv', 'Rules of the Staatsbürgerschaftstest (StbP-V), the StbG requirements and the ÖIF exam rules, each with its legal source'),
 ('quellen.csv', 'All sources with URL, terms of use and access date'),
]

def also_block():
    return open(ALSO, encoding='utf-8').read().strip() + '\n' if os.path.exists(ALSO) else ''

def readme():
    ft = '\n'.join(f'| `data/{f}` | {rows(f)} | {d} |' for f, d in FILES)
    also = also_block()
    return f'''# {TITLE}

**[Integrationsprüfung (integrationspruefung.at)]({SITE})** publishes this open dataset. The site explains the ÖIF Integrationsprüfung A2 and B1, the Staatsbürgerschaftstest and the Austrian citizenship rules, and has free practice tests ([English version]({SITE_EN})). The dataset collects the official numbers and rules behind those pages in one place: every Austrian naturalisation since 1946, quarterly data up to September 2026, the pass rates of the ÖIF integration exams, and the rules of the citizenship test from the Staatsbürgerschaftsprüfungs-Verordnung.

Interactive practice tool built on this dataset: [Integrationsprüfung]({SITE})

**Version {VERSION} · Data checked on {CHECKED} · License: CC BY 4.0**
**Author:** Nesra Vomigarbi, Integrationsprüfung ([integrationspruefung.at]({SITE}))
**DOI:** [![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25002137.svg)](https://doi.org/10.5281/zenodo.25002137) [10.5281/zenodo.25002137](https://doi.org/10.5281/zenodo.25002137) (all versions: [10.5281/zenodo.25002136](https://doi.org/10.5281/zenodo.25002136)) · Zenodo record: https://zenodo.org/records/25002137
*German title: {TITLE_DE}*

Integrationsprüfung is an independent exam-preparation site. It is not a government service and does not speak for Statistik Austria, the ÖIF or any Austrian authority.

## Summary

To become an Austrian citizen by grant (Verleihung), applicants must in general prove German skills under § 7 Abs. 2 Z 2 Integrationsgesetz (in practice the ÖIF Integrationsprüfung B1, Modul 2) and pass a written test on the democratic order and the history of Austria and of their Bundesland (§ 10a StbG). The test has 18 questions, 6 from each of 3 areas, and lasts 2 hours. It is passed with half of the points in every area or two thirds of all points (StbP-V §§ 3–5).

This dataset contains:

1. **Naturalisation statistics from Statistik Austria** (Statistik der Einbürgerungen): the series since 1946 by Bundesland, the naturalisation rate since 1991, quarters from 2002 to Q3 2026, and 2014–2025 tables by legal basis, former nationality, age and sex, with 2025 detail by Bundesland;
2. **ÖIF integration exam results**: all A2 and B1 attempts, passes and fails per year and Bundesland from October 2017 to March 2023, and the official pass rates 2023–2025, both from answers of the federal government to parliamentary questions;
3. **The rules** of the Staatsbürgerschaftstest, the key StbG requirements and the ÖIF exam rules (format, fee, pass rule, repeats), each with its paragraph and link.

Only official sources are used. Values are copied unchanged; reshaping and derived values are labelled. The site's guides: [Staatsbürgerschaftstest]({SITE}staatsbuergerschaftstest/) · [Österreichische Staatsbürgerschaft]({SITE}staatsbuergerschaft/) · [ÖIF-Prüfung B1]({SITE}b1/) · [ÖIF-Prüfung A2]({SITE}a2/).

## Key figures (calculated from the files)

| | Value |
|---|---|
| Naturalisations 2025 (incl. residents abroad) | 25,095 (2024: 21,891), of which 15,512 residents of Austria and 9,583 abroad |
| Naturalisations Q1–Q3 2026 (provisional) | 19,930, of which 14,171 residents of Austria and 5,759 abroad |
| Largest Bundesländer 2025 | Wien 5,078, Niederösterreich 2,557, Oberösterreich 2,241 |
| Naturalisation rate 2025 (residents) | 0.83 per 100 non-Austrian residents (Niederösterreich 1.19, Salzburg 0.51) |
| Highest year since 1946 | 1946: 82,161; lowest: 1965: 3,999 |
| Descendants of persecuted persons (§ 58c) 2025 | 9,521 (2021: 6,427) |
| Largest former nationalities 2025 | Israel 4,972, Syria 3,190, USA 2,854, Türkei 1,636, Afghanistan 1,302 |
| ÖIF B1 pass rate | 62.2 % in 2018 (10,209 of 16,407 attempts, derived) → 55 % 2023, 53 % 2024, 49 % 2025 (official) |
| ÖIF A2 pass rate | 60.5 % in 2018 (derived) → 53 % 2023, 50 % 2024, 48 % 2025 (official) |
| Average attempts per person, B1 | 1.24 (2023), 1.36 (2024), 1.48 (2025) |
| Staatsbürgerschaftstest | 18 questions, 4 options (1–3 correct), 2 hours, pass with ½ per area or ⅔ overall (12 of 18) |

## Files

| File | Rows | Content |
|---|---|---|
{ft}

All files are UTF-8 CSV with a header row, in long format (one value per row).

## Column dictionary

- `jahr` year; `quartal` 1–4; `gebiet` one of: Österreich (Inland) = residents of Austria, the 9 Bundesländer (place of residence), Ausland = residents abroad, Österreich mit Ausland = total.
- `einbuergerungen` number of persons naturalised (final decisions, Statistik Austria). Empty = "-" (no cases) or "." (not available) in the source. Before 1966, cases abroad are included in the Bundesland that granted citizenship (source footnote), so `Ausland` starts in 1966.
- `einbuergerungsrate_prozent` naturalisations of residents per 100 non-Austrian residents, as published (rounded to 4 decimals by us).
- `abschnitt` the section heading of the source table (for example Rechtsgrund, Geburtslandgruppen, Flüchtlingsstatus, Wohnbundesland); `merkmal` / `rechtsgrund` / `bisherige_staatsangehoerigkeit` / `altersgruppe` the row label exactly as in the source.
- `ebene` (nationality tables): `insgesamt` total, `gruppe` group row (sub-total), `staat` single country. Sum only `staat` rows to avoid double counting. In the 2025 table "EU-Staaten" is a group that contains the two EU groups below it.
- `geschlecht` Insgesamt / Männer / Frauen (age table).
- `davon_58c_politisch_verfolgte`, `davon_58c_nachkommen` cases under § 58c StbG among `einbuergerungen_insgesamt`.
- ÖIF tables: `niveau` A2 or B1; `bundesland` Österreich or one of the 9 Länder (counted since 2018); `jahr` 2017 = October–December 2017 only, 2023 (Q1) = January–March 2023; `antritte` exam attempts (not persons), `bestanden`, `nicht_bestanden`; `erfolgsquote_prozent_berechnet` = 100 × bestanden / antritte, **derived by us**; `erfolgsquote_prozent` and `antritte_pro_person` official values from 5212/AB.
- Rules table: `fakt_id`, `bereich`, `beschreibung`, `wert`, `einheit`, `rechtsgrundlage_oder_stelle`, `quelle_url`, `hinweis`.

## Method

1. Downloaded the Statistik Austria spreadsheet `neu_Einbuergerungen.ods` on 5 December 2026 and converted tables 1, 2, 4, 5, 6, 8, 11, 12 and 13 to long format with `scripts/build.py`. No values were changed.
2. Checks: the four quarters of each year in table 13 add up to the annual values in table 2 for every year 2002–2025 and every area; Q1–Q3 2026 match the press release of 11 November 2026 (19,930 / 14,171 / 5,759); 2025 matches the press release of 18 February 2026.
3. Transcribed the A2 and B1 tables of 14962/AB from the PDF. Every row was checked: passed + failed = attempts, and the 9 Länder add up to the Austrian total in every year from 2018.
4. Took the 2023–2025 pass rates and attempts per person from 5212/AB as published (whole percent).
5. Took the rules from the current RIS versions of the StbP-V and the StbG and from the ÖIF Prüfungsordnung 01/2024.

## Known limitations

- The 2026 quarters are provisional.
- The ÖIF counts attempts, not persons, and does not record why someone takes the exam, so the figures include exams not taken for Modul 1/2 or citizenship.
- Pass rates for 2018–2022 are our calculation; the official rates for 2023–2025 are rounded to whole percent. The two series overlap only in Q1 2023 (55.4 % derived vs 55 % official for the full year).
- No question catalogue of the Staatsbürgerschaftstest is included. The tests are held by each Landesregierung (StbP-V § 1), and the Bundesland topics are set by a regulation of each Land (StbP-V § 2 Abs. 3).
- Row labels are in German, exactly as in the sources.

## Sources

- Statistik Austria, Statistik der Einbürgerungen, tables `neu_Einbuergerungen.ods`: https://www.statistik.at/fileadmin/pages/436/neu_Einbuergerungen.ods (topic page: https://www.statistik.at/statistiken/bevoelkerung-und-soziales/bevoelkerung/migration-und-einbuergerung/einbuergerungen)
- Statistik Austria, press releases of 18 February 2026 (year 2025) and 11 November 2026 (Q1–Q3 2026): https://www.statistik.at/fileadmin/announcement/2026/02/20260218Einbuergerungen2025.pdf, https://www.statistik.at/fileadmin/announcement/2026/11/20261111Einbuergerungen2026Q3.pdf
- Parliamentary answer 14962/AB XXVII. GP (4 September 2023): https://www.parlament.gv.at/dokument/XXVII/AB/14962/imfname_1581240.pdf
- Parliamentary answer 5212/AB XXVIII. GP (10 June 2026): https://www.parlament.gv.at/dokument/XXVIII/AB/5212/imfname_1763657.pdf
- Staatsbürgerschaftsprüfungs-Verordnung (RIS): https://www.ris.bka.gv.at/GeltendeFassung.wxe?Abfrage=Bundesnormen&Gesetzesnummer=20004685
- Staatsbürgerschaftsgesetz 1985 (RIS): https://www.ris.bka.gv.at/GeltendeFassung.wxe?Abfrage=Bundesnormen&Gesetzesnummer=10005579
- ÖIF, Prüfungsordnung A2–B1, Version 01/2024: https://www.integrationsfonds.at/fileadmin/user_upload/OEIF_Pruefungsordnung_A2-B1_Stand_Jaenner_2024.pdf
- Official overview of the Integrationsvereinbarung: https://www.oesterreich.gv.at/de/themen/menschen_aus_anderen_staaten/aufenthalt/3/Seite.120500

Full list with terms of use: `data/quellen.csv`.

## License and citation

The compilation, reshaping and derived values are released under **CC BY 4.0** (see `LICENSE`).

- Statistik Austria figures: © STATISTIK AUSTRIA. Reproduction, distribution and making available for commercial and non-commercial purposes is permitted with the source "STATISTIK AUSTRIA" and correct reproduction (Impressum). Quelle: STATISTIK AUSTRIA, Statistik der Einbürgerungen, abgerufen am 5.12.2026, eigene Darstellung.
- Laws and regulations (StbG, StbP-V) are official works without copyright (§ 7 UrhG).
- ÖIF and parliamentary figures are facts quoted with their source; the documents themselves are not reproduced.

> Vomigarbi, N. (2026). *{TITLE}* (Version {VERSION}) [Data set]. Zenodo. https://doi.org/10.5281/zenodo.25002137

Interactive practice tool built on this dataset: [Integrationsprüfung]({SITE})

Interaktives Übungstool auf Basis dieser Daten: [Integrationsprüfung]({SITE})
{('\n' + also) if also else ''}'''

open(os.path.join(ROOT, 'README.md'), 'w', encoding='utf-8').write(readme())

KEYWORDS = ['Staatsbürgerschaftstest', 'Integrationsprüfung', 'ÖIF', 'Einbürgerung', 'Austria', 'Österreich', 'naturalisation', 'citizenship', 'Statistik Austria', 'open data']
DESC = (f'Open dataset by Integrationsprüfung ({SITE}): Austrian naturalisation statistics from Statistik Austria (1946–2025 by Bundesland, '
        'quarters to Q3 2026, legal basis, nationality, age, § 58c), ÖIF integration exam A2/B1 attempts and pass rates 2017–2025 from parliamentary answers, '
        'and the rules of the Staatsbürgerschaftstest (StbP-V) and StbG. Official sources only, CC BY 4.0.')
meta = {
 'title': TITLE, 'title_de': TITLE_DE, 'short_description': DESC, 'keywords': KEYWORDS,
 'author': 'Nesra Vomigarbi', 'publisher_brand': 'Integrationsprüfung', 'website': SITE, 'website_en': SITE_EN,
 'related_pages': [SITE + 'staatsbuergerschaftstest/', SITE + 'staatsbuergerschaft/', SITE + 'b1/', SITE + 'a2/'],
 'license': 'CC-BY-4.0', 'language': ['de', 'en'], 'version': VERSION, 'date_checked': '2026-12-05',
 'temporal_coverage': '1946-01-01/2026-09-30', 'spatial_coverage': 'Austria (AT), 9 Bundesländer', 'upload_type': 'dataset',
 'files': [f for f, _ in FILES], 'repository': REPO,
 'suggested_citation': f'Vomigarbi, N. (2026). {TITLE} (Version {VERSION}) [Data set]. Zenodo. https://doi.org/10.5281/zenodo.25002137',
}
json.dump(meta, open(os.path.join(ROOT, 'metadata.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
open(os.path.join(ROOT, 'CITATION.cff'), 'w', encoding='utf-8').write(f'''cff-version: 1.2.0
message: "If you use this dataset, please cite it as below."
title: "{TITLE}"
authors:
  - family-names: Vomigarbi
    given-names: Nesra
    affiliation: "Integrationsprüfung (integrationspruefung.at)"
type: dataset
version: {VERSION}
date-released: "2026-12-05"
doi: 10.5281/zenodo.25002137
identifiers:
  - type: doi
    value: 10.5281/zenodo.25002137
    description: "Zenodo"
  - type: doi
    value: 10.17632/b7hvz2n8v2.1
    description: "Mendeley Data"
license: CC-BY-4.0
url: "{SITE}"
repository-code: "{REPO}"
keywords:
''' + ''.join(f'  - {k}\n' for k in KEYWORDS))
print('ok')
