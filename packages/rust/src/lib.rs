//! Austrian naturalisation statistics (Statistik Austria, 1946-2026), ÖIF integration exam A2/B1 pass rates and Staatsbürgerschaftstest rules as CSV.
//!
//! Homepage: <https://integrationspruefung.at/>
use std::collections::HashMap;

pub const HOMEPAGE: &str = "https://integrationspruefung.at/";
pub const VERSION: &str = "1.0.0";

const DATA: &[(&str, &str)] = &[
    ("einbuergerungen_1946_2025_bundesland", include_str!("../data/einbuergerungen_1946_2025_bundesland.csv")),
    ("einbuergerungen_2025_rechtsgrund_bundesland", include_str!("../data/einbuergerungen_2025_rechtsgrund_bundesland.csv")),
    ("einbuergerungen_2025_staatsangehoerigkeit_bundesland", include_str!("../data/einbuergerungen_2025_staatsangehoerigkeit_bundesland.csv")),
    ("einbuergerungen_58c_staatsangehoerigkeit_2021_2025", include_str!("../data/einbuergerungen_58c_staatsangehoerigkeit_2021_2025.csv")),
    ("einbuergerungen_alter_geschlecht_2014_2025", include_str!("../data/einbuergerungen_alter_geschlecht_2014_2025.csv")),
    ("einbuergerungen_inland_merkmale_2014_2025", include_str!("../data/einbuergerungen_inland_merkmale_2014_2025.csv")),
    ("einbuergerungen_quartal_2002_2026_bundesland", include_str!("../data/einbuergerungen_quartal_2002_2026_bundesland.csv")),
    ("einbuergerungen_rechtsgrund_2014_2025", include_str!("../data/einbuergerungen_rechtsgrund_2014_2025.csv")),
    ("einbuergerungen_staatsangehoerigkeit_2014_2025", include_str!("../data/einbuergerungen_staatsangehoerigkeit_2014_2025.csv")),
    ("einbuergerungsrate_1991_2025_bundesland", include_str!("../data/einbuergerungsrate_1991_2025_bundesland.csv")),
    ("oeif_integrationspruefung_antritte_2017_2023q1_bundesland", include_str!("../data/oeif_integrationspruefung_antritte_2017_2023q1_bundesland.csv")),
    ("oeif_integrationspruefung_erfolgsquote_2023_2025", include_str!("../data/oeif_integrationspruefung_erfolgsquote_2023_2025.csv")),
    ("quellen", include_str!("../data/quellen.csv")),
    ("regeln_staatsbuergerschaftstest_integrationspruefung", include_str!("../data/regeln_staatsbuergerschaftstest_integrationspruefung.csv")),
];

/// Names of all bundled tables.
pub const TABLES: &[&str] = &["einbuergerungen_1946_2025_bundesland", "einbuergerungen_2025_rechtsgrund_bundesland", "einbuergerungen_2025_staatsangehoerigkeit_bundesland", "einbuergerungen_58c_staatsangehoerigkeit_2021_2025", "einbuergerungen_alter_geschlecht_2014_2025", "einbuergerungen_inland_merkmale_2014_2025", "einbuergerungen_quartal_2002_2026_bundesland", "einbuergerungen_rechtsgrund_2014_2025", "einbuergerungen_staatsangehoerigkeit_2014_2025", "einbuergerungsrate_1991_2025_bundesland", "oeif_integrationspruefung_antritte_2017_2023q1_bundesland", "oeif_integrationspruefung_erfolgsquote_2023_2025", "quellen", "regeln_staatsbuergerschaftstest_integrationspruefung"];

/// One bundled CSV file as text.
pub fn raw_csv(name: &str) -> Option<&'static str> {
    let name = name.strip_suffix(".csv").unwrap_or(name);
    DATA.iter().find(|(n, _)| *n == name).map(|(_, c)| *c)
}

fn parse(text: &str) -> Vec<Vec<String>> {
    let mut rows = Vec::new();
    let mut row = Vec::new();
    let mut field = String::new();
    let mut q = false;
    let mut it = text.chars().peekable();
    while let Some(c) = it.next() {
        if q {
            if c == '"' {
                if it.peek() == Some(&'"') { field.push('"'); it.next(); } else { q = false; }
            } else { field.push(c); }
        } else if c == '"' { q = true; }
        else if c == ',' { row.push(std::mem::take(&mut field)); }
        else if c == '\n' { row.push(std::mem::take(&mut field)); rows.push(std::mem::take(&mut row)); }
        else if c != '\r' { field.push(c); }
    }
    if !field.is_empty() || !row.is_empty() { row.push(field); rows.push(row); }
    rows
}

/// One bundled CSV file as rows of column name -> value.
pub fn table(name: &str) -> Option<Vec<HashMap<String, String>>> {
    let rows = parse(raw_csv(name)?);
    let (head, body) = rows.split_first()?;
    Some(body.iter().map(|r| head.iter().cloned().zip(r.iter().cloned()).collect()).collect())
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn counts() {
        for t in TABLES { assert!(!table(t).unwrap().is_empty()); }
        let rows = table("einbuergerungen_1946_2025_bundesland").unwrap();
        assert!(rows.iter().any(|r| r["jahr"] == "2025" && r["gebiet"] == "Österreich mit Ausland" && r["einbuergerungen"] == "25095"));
    }
}
