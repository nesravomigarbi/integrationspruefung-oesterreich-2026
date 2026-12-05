"""Austrian naturalisation statistics (Statistik Austria, 1946-2026), ÖIF integration exam A2/B1 pass rates and Staatsbürgerschaftstest rules as CSV."""

from __future__ import annotations

import csv
import io
from functools import lru_cache
from importlib.resources import files
from pathlib import Path
from typing import Dict, List, Optional, Union

__version__ = "1.0.0"
__author__ = "Nesra Vomigarbi"
HOMEPAGE = "https://integrationspruefung.at/"
TABLES = ["einbuergerungen_1946_2025_bundesland", "einbuergerungen_2025_rechtsgrund_bundesland", "einbuergerungen_2025_staatsangehoerigkeit_bundesland", "einbuergerungen_58c_staatsangehoerigkeit_2021_2025", "einbuergerungen_alter_geschlecht_2014_2025", "einbuergerungen_inland_merkmale_2014_2025", "einbuergerungen_quartal_2002_2026_bundesland", "einbuergerungen_rechtsgrund_2014_2025", "einbuergerungen_staatsangehoerigkeit_2014_2025", "einbuergerungsrate_1991_2025_bundesland", "oeif_integrationspruefung_antritte_2017_2023q1_bundesland", "oeif_integrationspruefung_erfolgsquote_2023_2025", "quellen", "regeln_staatsbuergerschaftstest_integrationspruefung"]
MAIN_TABLE = "einbuergerungen_1946_2025_bundesland"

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
        raise KeyError(f"unknown table: {name} (see TABLES)")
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
