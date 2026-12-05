#!/usr/bin/env python3
"""Build the AT dataset CSVs from official sources in _raw/.
Sources: Statistik Austria neu_Einbuergerungen.ods (Tabellen 1-13), parliamentary answers
14962/AB (XXVII. GP) and 5212/AB (XXVIII. GP), StbP-V (RIS), StbG (RIS), ÖIF Prüfungsordnung A2-B1 01/2024.
Run from the dataset folder: python3 scripts/build.py"""
import csv, os, re
import pandas as pd

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
RAW = os.path.join(ROOT, '_raw'); DATA = os.path.join(ROOT, 'data')
ODS = os.path.join(RAW, 'neu_Einbuergerungen.ods')
CHECKED = '2026-12-05'
SA = 'STATISTIK-AUSTRIA-ODS'
GEBIETE = ['Österreich (Inland)', 'Burgenland', 'Kärnten', 'Niederösterreich', 'Oberösterreich', 'Salzburg',
           'Steiermark', 'Tirol', 'Vorarlberg', 'Wien', 'Ausland', 'Österreich mit Ausland']
sheets = pd.read_excel(ODS, engine='odf', sheet_name=None, header=None, dtype=object)

def out(name, header, rows):
    with open(os.path.join(DATA, name + '.csv'), 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f, lineterminator='\n'); w.writerow(header); w.writerows(rows)
    print(f'{name}: {len(rows)} rows')

def clean_label(s):
    return re.sub(r'\s+', ' ', str(s)).strip()

def strip_fn(s):
    # remove trailing footnote digits glued to words ("Einbürgerungsrate1", "Konventionsflüchtling3", "Rechtsgrund2")
    for a, b in [('Einbürgerungsrate1', 'Einbürgerungsrate'), ('Rechtsgrund2', 'Rechtsgrund'), ('Konventionsflüchtling3', 'Konventionsflüchtling'),
                 ('Konventionsflüchtling2', 'Konventionsflüchtling'), ('Familienstand1)', 'Familienstand')]:
        s = s.replace(a, b)
    return s

def num(v):
    if v is None or (isinstance(v, float) and pd.isna(v)): return ''
    s = str(v).strip()
    if s in ('-', '.', ''): return ''
    f = float(s)
    return str(int(f)) if f == int(f) else repr(round(f, 4))

def is_empty(v):
    return v is None or (isinstance(v, float) and pd.isna(v)) or str(v).strip() == ''

def year_table(sheet, value_kind='einbuergerungen'):
    """Rows = Merkmal, columns = years. Returns long rows (abschnitt, merkmal, jahr, wert)."""
    df = sheets[sheet]
    years = [int(float(y)) for y in df.iloc[1, 1:] if not is_empty(y)]
    rows = []; section = ''
    for i in range(2, len(df)):
        r = df.iloc[i].tolist(); lab = r[0]
        if not is_empty(lab) and str(lab).startswith('Q: STATISTIK'): break
        vals = r[1:1 + len(years)]
        if is_empty(lab) and not is_empty(vals[0]) and all(is_empty(v) for v in vals[1:]):
            section = clean_label(vals[0]); continue
        if all(is_empty(v) for v in vals):
            section = strip_fn(clean_label(lab)); continue
        for y, v in zip(years, vals):
            rows.append([section, strip_fn(clean_label(lab)), y, num(v)])
    return rows

def gebiet_table(sheet):
    """Rows = Merkmal, columns = 12 Gebiete (2025)."""
    df = sheets[sheet]
    rows = []; section = ''
    for i in range(2, len(df)):
        r = df.iloc[i].tolist(); lab = r[0]
        if not is_empty(lab) and str(lab).startswith('Q: STATISTIK'): break
        vals = r[1:13]
        if is_empty(lab) and not is_empty(vals[0]) and all(is_empty(v) for v in vals[1:]):
            section = clean_label(vals[0]); continue
        if all(is_empty(v) for v in vals):
            section = strip_fn(clean_label(lab)); continue
        for g, v in zip(GEBIETE, vals):
            rows.append([section, strip_fn(clean_label(lab)), g, num(v)])
    return rows

def quelle_cell(sheet):
    df = sheets[sheet]
    for i in range(len(df)):
        v = df.iloc[i, 0]
        if not is_empty(v) and str(v).startswith('Q: STATISTIK'):
            m = re.search(r'Erstellt am (\d\d\.\d\d\.\d{4})', str(v)); return m.group(1) if m else ''
    return ''

GRUPPEN = {'EU-Staaten', 'EU-Staaten vor 2004', 'EU-Beitrittsstaaten ab 2004', 'EFTA-Staaten, assoz. Kleinstaaten, Vereinigtes Königreich',
           'Europäische Drittstaaten (inkl. Türkei)', 'Afrika', 'Amerika', 'Asien (ohne Türkei, Zypern)', 'Asien', 'Australien und Ozeanien',
           'Ozeanien', 'Staatenlos, Unbekannt, Ungeklärt'}
def ebene(label):
    if label in ('Insgesamt', 'Österreich einschließlich Auslandsfälle zusammen'): return 'insgesamt'
    return 'gruppe' if label in GRUPPEN else 'staat'
def with_ebene(rows, idx=1):
    return [r[:idx + 1] + [ebene(r[idx])] + r[idx + 1:] for r in rows]

# ---- Tabelle 2: since 1946 absolute + rate since 1991
df = sheets['Tabelle_2']; abs_rows = []; rate_rows = []; mode = None
for i in range(2, len(df)):
    r = df.iloc[i].tolist()
    if is_empty(r[0]) and not is_empty(r[1]):
        mode = 'rate' if 'rate' in str(r[1]) else 'abs'; continue
    if not is_empty(r[0]) and str(r[0]).startswith('Q: STATISTIK'): break
    y = int(float(r[0]))
    for g, v in zip(GEBIETE, r[1:13]):
        (abs_rows if mode == 'abs' else rate_rows).append([y, g, num(v)])
abs_rows = [x for x in abs_rows if not (x[1] == 'Ausland' and x[2] == '')]
rate_rows = [x for x in rate_rows if x[2] != '']
out('einbuergerungen_1946_2025_bundesland', ['jahr', 'gebiet', 'einbuergerungen'], abs_rows)
out('einbuergerungsrate_1991_2025_bundesland', ['jahr', 'gebiet', 'einbuergerungsrate_prozent'], rate_rows)

# ---- Tabelle 13: quarters since 2002
df = sheets['Tabelle_13']; q_rows = []
for i in range(3, len(df)):
    r = df.iloc[i].tolist()
    if is_empty(r[0]) or str(r[0]).startswith('Q: STATISTIK'): break
    m = re.match(r'(\d)\. Quartal (\d{4})', str(r[0]))
    for g, v in zip(GEBIETE, r[1:13]):
        q_rows.append([int(m.group(2)), int(m.group(1)), g, num(v)])
out('einbuergerungen_quartal_2002_2026_bundesland', ['jahr', 'quartal', 'gebiet', 'einbuergerungen'], q_rows)

# ---- year tables
out('einbuergerungen_inland_merkmale_2014_2025', ['abschnitt', 'merkmal', 'jahr', 'wert'], year_table('Tabelle1'))
out('einbuergerungen_rechtsgrund_2014_2025', ['abschnitt', 'rechtsgrund', 'jahr', 'einbuergerungen'], year_table('Tabelle_5'))
out('einbuergerungen_staatsangehoerigkeit_2014_2025', ['abschnitt', 'bisherige_staatsangehoerigkeit', 'ebene', 'jahr', 'einbuergerungen'], with_ebene(year_table('Tabelle_4')))
out('einbuergerungen_alter_geschlecht_2014_2025', ['geschlecht', 'altersgruppe', 'jahr', 'einbuergerungen'], year_table('Tabelle_6'))
# ---- 2025 by Gebiet
out('einbuergerungen_2025_rechtsgrund_bundesland', ['abschnitt', 'merkmal', 'gebiet', 'einbuergerungen'], gebiet_table('Tabelle_11'))
out('einbuergerungen_2025_staatsangehoerigkeit_bundesland', ['abschnitt', 'bisherige_staatsangehoerigkeit', 'ebene', 'gebiet', 'einbuergerungen'], with_ebene(gebiet_table('Tabelle_8')))

# ---- Tabelle 12: §58c by nationality 2021-2025
df = sheets['Tabelle_12']; rows = []; section = ''
years = [2021, 2022, 2023, 2024, 2025]
for i in range(4, len(df)):
    r = df.iloc[i].tolist(); lab = r[0]
    if not is_empty(lab) and str(lab).startswith('Q: STATISTIK'): break
    vals = r[1:16]
    if all(is_empty(v) for v in vals): section = clean_label(lab); continue
    for k, y in enumerate(years):
        a, b, c = vals[3 * k:3 * k + 3]
        rows.append([section, clean_label(lab), y, num(a), num(b), num(c)])
rows = with_ebene(rows)
out('einbuergerungen_58c_staatsangehoerigkeit_2021_2025', ['abschnitt', 'bisherige_staatsangehoerigkeit', 'ebene', 'jahr', 'einbuergerungen_insgesamt', 'davon_58c_politisch_verfolgte', 'davon_58c_nachkommen'], rows)

# ---- ÖIF: 14962/AB (Antritte/bestanden/nicht bestanden, A2 and B1, Oct 2017 - Q1 2023), transcribed from the PDF tables
Y = ['2017', '2018', '2019', '2020', '2021', '2022', '2023 (Q1)']
AB = {
 'A2': {'Österreich': ([312, 9725, 12667, 10264, 18108, 24374, 8068], [198, 5881, 7007, 5785, 10019, 12695, 4219], [114, 3844, 5660, 4479, 8089, 11679, 3849]),
  'Wien': ([None, 3748, 5356, 4775, 9666, 14841, 4660], [None, 2264, 3008, 2707, 5559, 8167, 2392], [None, 1484, 2348, 2068, 4107, 6674, 2268]),
  'Burgenland': ([None, 85, 146, 45, 155, 63, 83], [None, 48, 91, 31, 101, 37, 58], [None, 37, 55, 14, 54, 26, 25]),
  'Oberösterreich': ([None, 2553, 2945, 2309, 2885, 3061, 1233], [None, 1421, 1427, 1226, 1474, 1452, 655], [None, 1132, 1518, 1083, 1411, 1609, 578]),
  'Niederösterreich': ([None, 363, 824, 521, 1076, 1293, 382], [None, 250, 483, 289, 614, 664, 223], [None, 113, 341, 232, 462, 629, 159]),
  'Kärnten': ([None, 293, 368, 264, 438, 567, 188], [None, 194, 201, 146, 235, 278, 90], [None, 99, 167, 118, 203, 289, 98]),
  'Salzburg': ([None, 615, 769, 550, 815, 841, 297], [None, 369, 434, 328, 423, 368, 162], [None, 246, 335, 222, 392, 473, 135]),
  'Steiermark': ([None, 859, 840, 741, 1339, 1566, 563], [None, 607, 549, 456, 769, 841, 342], [None, 252, 291, 285, 570, 725, 221]),
  'Tirol': ([None, 528, 710, 451, 959, 1355, 445], [None, 331, 423, 255, 465, 545, 211], [None, 197, 287, 196, 494, 810, 234]),
  'Vorarlberg': ([None, 681, 709, 608, 775, 787, 217], [None, 397, 391, 347, 379, 343, 86], [None, 284, 318, 261, 396, 444, 131])},
 'B1': {'Österreich': ([1597, 16407, 15439, 13867, 20057, 21969, 5977], [990, 10209, 9262, 8957, 12380, 12995, 3313], [607, 6198, 6177, 4910, 7677, 8974, 2664]),
  'Wien': ([None, 8699, 7932, 7980, 12069, 13603, 3803], [None, 5711, 5012, 5258, 7654, 8260, 2130], [None, 2988, 2920, 2722, 4415, 5343, 1673]),
  'Burgenland': ([None, 101, 105, 40, 166, 137, 25], [None, 63, 59, 29, 96, 80, 23], [None, 38, 46, 11, 70, 57, 2]),
  'Oberösterreich': ([None, 3037, 2959, 2336, 2622, 2443, 733], [None, 1674, 1550, 1449, 1576, 1376, 401], [None, 1363, 1409, 887, 1046, 1067, 332]),
  'Niederösterreich': ([None, 515, 900, 569, 817, 1039, 244], [None, 306, 508, 349, 499, 603, 154], [None, 209, 392, 220, 318, 436, 90]),
  'Kärnten': ([None, 588, 509, 367, 527, 578, 95], [None, 372, 288, 230, 308, 337, 53], [None, 216, 221, 137, 219, 241, 42]),
  'Salzburg': ([None, 797, 931, 638, 918, 873, 197], [None, 486, 565, 403, 537, 466, 111], [None, 311, 366, 235, 381, 407, 86]),
  'Steiermark': ([None, 1154, 959, 945, 1417, 1583, 358], [None, 794, 662, 648, 945, 1002, 188], [None, 360, 297, 297, 472, 581, 170]),
  'Tirol': ([None, 774, 568, 367, 760, 1010, 296], [None, 423, 298, 243, 420, 542, 147], [None, 351, 270, 124, 340, 468, 149]),
  'Vorarlberg': ([None, 742, 576, 625, 761, 703, 226], [None, 380, 320, 348, 345, 329, 106], [None, 362, 256, 277, 416, 374, 120])}}
rows = []; problems = []
for niveau, d in AB.items():
    for land, (t, b, n) in d.items():
        for k, y in enumerate(Y):
            if t[k] is None: continue
            if t[k] != b[k] + n[k]: problems.append((niveau, land, y, 'sum'))
            q = round(100 * b[k] / t[k], 1)
            rows.append([niveau, land, y, t[k], b[k], n[k], q])
    for k, y in enumerate(Y[1:], 1):
        for idx in range(3):
            s = sum(d[l][idx][k] for l in d if l != 'Österreich')
            if s != d['Österreich'][idx][k]: problems.append((niveau, y, idx, s, d['Österreich'][idx][k]))
assert not problems, problems
out('oeif_integrationspruefung_antritte_2017_2023q1_bundesland', ['niveau', 'bundesland', 'jahr', 'antritte', 'bestanden', 'nicht_bestanden', 'erfolgsquote_prozent_berechnet'], rows)

out('oeif_integrationspruefung_erfolgsquote_2023_2025', ['niveau', 'jahr', 'erfolgsquote_prozent', 'antritte_pro_person', 'quelle'], [
    ['A2', 2023, 53, '1.28', '5212/AB'], ['A2', 2024, 50, '1.37', '5212/AB'], ['A2', 2025, 48, '1.43', '5212/AB'],
    ['B1', 2023, 55, '1.24', '5212/AB'], ['B1', 2024, 53, '1.36', '5212/AB'], ['B1', 2025, 49, '1.48', '5212/AB']])

# ---- Rules (facts), each with a source
RIS_STBPV = 'https://www.ris.bka.gv.at/GeltendeFassung.wxe?Abfrage=Bundesnormen&Gesetzesnummer=20004685'
RIS_STBG = 'https://www.ris.bka.gv.at/GeltendeFassung.wxe?Abfrage=Bundesnormen&Gesetzesnummer=10005579'
PO = 'https://www.integrationsfonds.at/fileadmin/user_upload/OEIF_Pruefungsordnung_A2-B1_Stand_Jaenner_2024.pdf'
facts = [
 ['S01', 'Staatsbürgerschaftstest', 'Fragen je Prüfungsbogen', '18', 'Fragen', 'StbP-V § 3 Abs. 1', RIS_STBPV, 'je 6 Fragen aus den 3 Prüfungsgebieten'],
 ['S02', 'Staatsbürgerschaftstest', 'Prüfungsgebiete', '3', 'Gebiete', 'StbP-V § 2 Abs. 1', RIS_STBPV, '1: demokratische Ordnung; 2: Geschichte Österreichs; 3: Geschichte des Bundeslandes'],
 ['S03', 'Staatsbürgerschaftstest', 'Antwortmöglichkeiten je Frage, davon richtig', '4 (1 bis 3 richtig)', '', 'StbP-V § 3 Abs. 1', RIS_STBPV, ''],
 ['S04', 'Staatsbürgerschaftstest', 'Bewertung', '1 Punkt je vollständig richtiger Frage; Teilpunkte bei teilweise richtiger Antwort; 0 Punkte, wenn eine falsche Antwort gewählt wurde', '', 'StbP-V § 3 Abs. 2', RIS_STBPV, ''],
 ['S05', 'Staatsbürgerschaftstest', 'Prüfungsdauer', '2', 'Stunden', 'StbP-V § 4 Abs. 2', RIS_STBPV, 'ohne Hilfsmittel (§ 4 Abs. 3)'],
 ['S06', 'Staatsbürgerschaftstest', 'Bestanden, wenn', 'in jedem Prüfungsgebiet mindestens die Hälfte der Punkte ODER insgesamt mindestens zwei Drittel der Punkte', '', 'StbP-V § 5 Abs. 2', RIS_STBPV, 'zwei Drittel von 18 Punkten = 12 Punkte (abgeleitet)'],
 ['S07', 'Staatsbürgerschaftstest', 'Wiederholungen', 'beliebig oft', '', 'StbP-V § 6 Abs. 1', RIS_STBPV, ''],
 ['S08', 'Staatsbürgerschaftstest', 'Prüfungstermine', 'nach Bedarf, mindestens einmal im Kalenderhalbjahr, durch die Landesregierung', '', 'StbP-V § 1 Abs. 1', RIS_STBPV, ''],
 ['S09', 'Staatsbürgerschaftstest', 'Verständigung über Termin und Prüfungsstoff', 'mindestens 8 Wochen vor dem Termin', '', 'StbP-V § 1 Abs. 2', RIS_STBPV, ''],
 ['G01', 'Staatsbürgerschaftsgesetz', 'Nachweise für jede Verleihung', 'Deutschkenntnisse gemäß § 7 Abs. 2 Z 2 IntG und Grundkenntnisse der demokratischen Ordnung sowie der Geschichte Österreichs und des Bundeslandes', '', 'StbG § 10a Abs. 1', RIS_STBG, 'Ausnahmen in § 10a Abs. 2, u. a. Fälle der §§ 58c und 57 sowie unmündige Minderjährige'],
 ['G02', 'Staatsbürgerschaftsgesetz', 'Grundregel Aufenthaltsdauer (§ 10)', 'mindestens 10 Jahre rechtmäßig und ununterbrochen im Bundesgebiet, davon mindestens 5 Jahre niedergelassen', '', 'StbG § 10 Abs. 1 Z 1', RIS_STBG, 'Fassung vom 21.11.2026 abgerufen; kürzere Fristen in §§ 11a, 12 u. a.'],
 ['I01', 'ÖIF-Integrationsprüfung', 'Prüfungsformate', 'ÖIF-Test A2; Integrationsprüfung A2 mit Werteinhalten (Modul 1); DTÖ A2/B1; Integrationsprüfung B1 mit Werteinhalten (Modul 2)', '', 'ÖIF Prüfungsordnung A2-B1, Version 01/2024, Punkt 1', PO, ''],
 ['I02', 'ÖIF-Integrationsprüfung', 'Gebühr Integrationsprüfung A2 oder B1 mit Werteinhalten (beim ÖIF)', '176', 'EUR', 'ÖIF Prüfungsordnung A2-B1, Punkt 8', PO, 'ÖIF-Test A2 / DTÖ: 153 EUR'],
 ['I03', 'ÖIF-Integrationsprüfung', 'B1-Zeugnis Integrationsprüfung (Modul 2), wenn', 'bei einem Antritt B1 im Modul Sprechen und in Hören/Lesen oder Schreiben, und ausreichende Punktzahl bei den Werte-Fragen', '', 'ÖIF Prüfungsordnung A2-B1, Punkt 16', PO, ''],
 ['I04', 'ÖIF-Integrationsprüfung', 'Ergebnis', 'grundsätzlich innerhalb von 15 Werktagen', '', 'ÖIF Prüfungsordnung A2-B1, Punkt 16', PO, ''],
 ['I05', 'ÖIF-Integrationsprüfung', 'Wiederholung', 'keine Teilbestätigungen; als Gesamtes beliebig oft wiederholbar', '', 'ÖIF Prüfungsordnung A2-B1, Punkt 17', PO, ''],
 ['I06', 'ÖIF-Integrationsprüfung', 'Zuständigkeit ÖIF für Integrationsprüfungen A2 und B1', 'seit 1. Oktober 2017', '', '14962/AB XXVII. GP, zu Frage 1', 'https://www.parlament.gv.at/dokument/XXVII/AB/14962/imfname_1581240.pdf', ''],
]
out('regeln_staatsbuergerschaftstest_integrationspruefung', ['fakt_id', 'bereich', 'beschreibung', 'wert', 'einheit', 'rechtsgrundlage_oder_stelle', 'quelle_url', 'hinweis'], facts)
