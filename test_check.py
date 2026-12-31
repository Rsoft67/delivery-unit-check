import pandas as pd

from check import clean, unit_shift

REF = pd.DataFrame({"compound": list("ABCD"), "pic50": [6.0, 7.0, 5.5, 8.0]})


def delivery(values, unit="nM", relation="="):
    return pd.DataFrame({"compound": list("ABCD"), "relation": relation, "value": values, "unit": unit})


def test_right_units_pass():
    rows, problems = clean(delivery([1000, 100, 3162, 10]))
    assert problems == []
    assert unit_shift(rows, REF)["verdict"] == "no sign of a unit mistake"


def test_micromolar_numbers_sent_as_nanomolar_are_found():
    rows, _ = clean(delivery([1, 0.1, 3.162, 0.01]))
    out = unit_shift(rows, REF)
    assert out["gap"] == 3.0 and out["verdict"] == "possible unit mistake"


def test_one_odd_compound_does_not_raise_an_alarm():
    rows, _ = clean(delivery([1, 100, 3162, 10]))
    assert unit_shift(rows, REF)["verdict"] == "no sign of a unit mistake"


def test_limits_are_kept_but_not_compared():
    rows, problems = clean(delivery([30, 30, 30, 30], relation=">"))
    assert len(rows) == 4 and problems == []
    assert unit_shift(rows, REF)["compared"] == 0


def test_bad_lines_are_listed_not_repaired():
    d = delivery([1000, 0, "n.d.", 10])
    d.loc[3, "unit"] = None
    rows, problems = clean(d)
    assert list(rows.compound) == ["A"]
    assert {p[2] for p in problems} == {"value is zero or negative", "value is not a number", "unit missing or unknown"}


def test_two_compounds_only_asks_the_lab():
    rows, _ = clean(delivery([1, 0.1, None, None]))
    assert "ask the lab" in unit_shift(rows, REF)["verdict"]
