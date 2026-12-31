"""Treat every publication in ChEMBL as a delivery, and the others as the reference.

    python fetch.py CHEMBL240 && python trial.py CHEMBL240.csv
"""
import sys

import pandas as pd

from check import clean, unit_shift

raw = pd.read_csv(sys.argv[1])
raw = raw[raw.document_chembl_id.notna()]
table = pd.DataFrame({
    "compound": raw.molecule_chembl_id, "document": raw.document_chembl_id,
    "relation": raw.standard_relation, "value": raw.standard_value, "unit": raw.standard_units})
rows, problems = clean(table)
print(len(raw), "lines,", len(rows), "usable,", (rows.relation == "=").sum(), "exact")
print(pd.Series([p[2] for p in problems]).value_counts().to_string())

exact = rows[rows.relation == "="].groupby(["compound", "document"], as_index=False).pic50.median()
exact["relation"] = "="
both = exact.merge(exact[["compound", "document", "pic50"]], on="compound", suffixes=("", "_other"))
both = both[both.document != both.document_other]
# the same number in two papers is usually a citation, not a second measurement
both = both[(both.pic50 - both.pic50_other).abs() > 1e-6]

results = []
for document, part in both.groupby("document"):
    delivery = part[["compound", "relation", "pic50"]].drop_duplicates()
    reference = part[["compound", "pic50_other"]].rename(columns={"pic50_other": "pic50"})
    line = {"document": document}
    for name, shift in (("as published", 0), ("x1000", -3), ("/1000", 3)):
        out = unit_shift(delivery.assign(pic50=delivery.pic50 + shift), reference)
        line["compared"], line[name] = out["compared"], out["verdict"].startswith("possible")
        if shift == 0:
            line["gap"] = out["gap"]
    results.append(line)
results = pd.DataFrame(results)
for least in (1, 2, 3, 5):
    part = results[results.compared >= least]
    print(f"at least {least} compared: {len(part)} documents, flagged as published {part['as published'].sum()}, "
          f"found x1000 {part['x1000'].mean():.0%}, found /1000 {part['/1000'].mean():.0%}")
print(results[results["as published"]][["document", "compared", "gap"]].to_string(index=False))
