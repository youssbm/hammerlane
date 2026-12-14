import pandas as pd

from hammerlane.features import assemble


def crashes(*dots):
    return pd.DataFrame({"dot_number": list(dots), "crashes": [1] * len(dots)}, dtype="int64")


def test_population_label_and_history(census, scores, as_of):
    X, y = assemble(census, scores, crashes(17), crashes(37), as_of, digit=7)
    # Carrier 27 has no inspections. Carrier 8 is not in the sample.
    assert list(X.index) == [7, 17, 37]
    assert y.to_dict() == {7: 0, 17: 0, 37: 1}
    assert X["crashes_last_12_months"].to_dict() == {7: 0.0, 17: 1.0, 37: 0.0}
    assert X.loc[17, "has_serious_unsafe_driving_violation"] == 1.0


def test_two_digit_years_before_the_snapshot_are_not_in_the_future(census, scores, as_of):
    X, _ = assemble(census, scores, crashes(), crashes(), as_of, digit=7)
    assert 46 < X.loc[7, "registration_age_years"] < 47
    assert (X["registration_age_years"] >= 0).all()


def test_no_identifier_or_label_among_the_features(census, scores, as_of):
    X, _ = assemble(census, scores, crashes(), crashes(7), as_of, digit=None)
    assert not {"dot", "dot_number", "crash_in_next_12_months", "telephone"} & set(X.columns)
    assert 8 in X.index
