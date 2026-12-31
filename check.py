"""Check an assay delivery before it enters the database.

    python check.py delivery.csv reference.csv

delivery.csv : compound, relation, value, unit
reference.csv: compound, pic50   (what the team already knows)
"""
import sys

import numpy as np
import pandas as pd

TO_MOLAR = {"M": 1, "mM": 1e-3, "uM": 1e-6, "µM": 1e-6, "nM": 1e-9, "pM": 1e-12}


def clean(delivery):
    """Return (usable rows with a pic50, list of problems)."""
    d = delivery.copy()
    d["relation"] = d.relation.fillna("").astype(str).str.strip()
    number = pd.to_numeric(d.value, errors="coerce")
    molar = d.unit.map(TO_MOLAR)
    problems = []

    def note(mask, text):
        problems.extend((int(i), d.compound[i], text) for i in d.index[mask])

    note(number.isna(), "value is not a number")
    note(number <= 0, "value is zero or negative")
    note(molar.isna(), "unit missing or unknown")
    note(~d.relation.isin(["=", "<", ">", "<=", ">="]), "relation missing or unknown")
    note(d.duplicated(["compound", "relation", "value", "unit"]), "same line twice")
    ok = (number > 0) & molar.notna() & d.relation.isin(["=", "<", ">", "<=", ">="])
    d = d[ok].copy()
    d["pic50"] = -np.log10(number[ok] * molar[ok])
    return d, problems


def unit_shift(delivery, reference, tolerance=0.5):
    """Compare with known values. A median gap close to 3 log units is the
    signature of nM written as uM, or the reverse.

    Values such as "> 30 uM" are kept in the data but not compared.
    """
    exact = delivery[delivery.relation == "="].groupby("compound").pic50.median()
    known = reference.groupby("compound").pic50.median()
    gap = (exact - known).dropna()
    if gap.empty:
        return {"compared": 0, "gap": None, "verdict": "nothing to compare"}
    middle = float(gap.median())
    if abs(abs(middle) - 3) < tolerance:
        verdict = "possible unit mistake" if len(gap) >= 3 else "possible unit mistake, few compounds: ask the lab"
    else:
        verdict = "no sign of a unit mistake"
    return {"compared": len(gap), "gap": round(middle, 2), "verdict": verdict}


if __name__ == "__main__":
    rows, problems = clean(pd.read_csv(sys.argv[1]))
    for line, compound, text in problems:
        print(f"row {line + 2}\t{compound}\t{text}")
    result = unit_shift(rows, pd.read_csv(sys.argv[2]))
    print(f"{result['compared']} known compounds compared, gap {result['gap']} log units: {result['verdict']}")
    sys.exit(1 if problems or "possible" in result["verdict"] else 0)
