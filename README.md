# delivery-unit-check

A lab sends a table of measurements. One column says nM, but the numbers were in µM. Nothing looks broken, and every compound in the table is now wrong by a factor of 1,000.

This small tool reads a delivery before it enters the database. It lists the lines that cannot be used, then compares the compounds that the team already knows. If the middle gap is close to 3 on the log scale (a factor of 1,000), it says so.

```
python check.py delivery.csv reference.csv
```

It never repairs a value. It says what to ask the lab.

## Trial on public data

I used public IC50 values for one well known target, hERG (ChEMBL, CHEMBL240). Each publication plays the role of a delivery, and all the others play the role of the reference. I used the first 12,954 lines sent by the ChEMBL service (of 19,130), because it stopped answering after that. 11,283 lines are usable and 8,197 have an exact value.

I then multiplied or divided each delivery by 1,000 to see if the tool finds the mistake.

| Known compounds in the delivery | Deliveries | Mistakes found | Flagged as published |
|---|---|---|---|
| 1 or more | 207 | 71 % | 7 |
| 3 or more | 25 | 80 % | 1 |
| 5 or more | 19 | 89 % | 0 |

Six of the seven publications flagged without any change from me differ from the others by a factor of 1,000, almost exactly (gap from 2.99 to 3.00). They are probably real unit mistakes, in the paper or in the copy. I did not open the papers to confirm it.

## Limits

- It needs compounds that are already known. With one or two, it only says "ask the lab".
- Two labs can disagree by a lot on the same compound. This is why some mistakes are missed.
- One target only. Values such as "> 30 µM" are kept, but not compared.
- A mistake on a few lines of a good table is not seen: the tool looks at the whole delivery.

## Run

```
pip install -r requirements.txt
python -m pytest
python fetch.py CHEMBL240
python trial.py CHEMBL240.csv
```

The data belongs to ChEMBL (EMBL-EBI), licence CC BY-SA 3.0. It is not copied here.
