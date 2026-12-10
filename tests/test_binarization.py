import numpy as np
import pandas as pd
import pytest

from graphfca.data.binarization import (
    CLINICAL_BIN_LABELS,
    build_formal_context,
    fit_clinical_reference_cutpoints,
    fit_quantile_cutpoints,
)


def sample_frame() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "age": [40, 45, 50, 55, 60, 65],
            "sex": [0, 1, 0, 1, 0, 1],
            "cp": [1, 2, 3, 4, 1, 2],
            "trestbps": [110, 115, 120, 125, 130, 135],
            "chol": [180, 190, 200, 210, 220, 230],
            "fbs": [0, 1, 0, 0, 1, 0],
            "restecg": [0, 1, 2, 0, 1, 2],
            "thalach": [170, 165, 160, 155, 150, 145],
            "exang": [0, 1, 0, 1, 0, 1],
            "oldpeak": [0.0, 0.5, 1.0, 1.5, 2.0, 2.5],
            "slope": [1, 2, 3, 1, 2, 3],
            "ca": [0, 1, 2, 3, np.nan, 1],
            "thal": [3, 6, 7, 3, np.nan, 7],
        }
    )


def test_context_is_binary_and_keeps_row_index() -> None:
    frame = sample_frame()
    train = frame.iloc[:4]
    test = frame.iloc[4:]

    cutpoints = fit_quantile_cutpoints(train, n_bins=3)
    train_context = build_formal_context(train, cutpoints)
    test_context = build_formal_context(test, cutpoints)

    assert train_context.index.equals(train.index)
    assert test_context.index.equals(test.index)
    assert train_context.columns.equals(test_context.columns)
    assert train_context.to_numpy().min() == 0
    assert train_context.to_numpy().max() == 1
    assert set(train_context.to_numpy().ravel()).issubset({0, 1})
    assert train_context.dtypes.eq("uint8").all()


def test_cumulative_encoding_respects_order() -> None:
    frame = sample_frame()
    cutpoints = fit_quantile_cutpoints(frame.iloc[:4], n_bins=3)

    context = build_formal_context(
        frame.iloc[[2]], cutpoints, ordinal_encoding="cumulative"
    )

    assert context.loc[2, "slope__at_least_2"] == 1
    assert context.loc[2, "slope__at_least_3"] == 1
    assert context.loc[2, "ca__at_least_1"] == 1
    assert context.loc[2, "ca__at_least_2"] == 1
    assert context.loc[2, "ca__at_least_3"] == 0


def test_missing_ordinal_and_nominal_values_get_attributes() -> None:
    frame = sample_frame()
    cutpoints = fit_quantile_cutpoints(frame.iloc[:4], n_bins=3)

    context = build_formal_context(frame.iloc[[4]], cutpoints)

    assert context.loc[4, "ca__missing"] == 1
    assert context.loc[4, "thal__missing"] == 1


def test_numeric_cutpoints_are_fit_on_supplied_rows_only() -> None:
    frame = sample_frame()
    train = frame.iloc[:4]
    cutpoints = fit_quantile_cutpoints(train, n_bins=3)

    expected = np.unique(
        np.quantile(train["age"], [0, 1 / 3, 2 / 3, 1])
    )[1:-1]
    np.testing.assert_allclose(cutpoints["age"], expected)


def test_numeric_missing_values_are_rejected() -> None:
    frame = sample_frame().iloc[:4].copy()
    frame.loc[frame.index[0], "age"] = np.nan

    with pytest.raises(ValueError, match="age"):
        fit_quantile_cutpoints(frame)


def test_unknown_category_is_rejected() -> None:
    frame = sample_frame()
    cutpoints = fit_quantile_cutpoints(frame.iloc[:4], n_bins=3)
    invalid = frame.iloc[[0]].copy()
    invalid.loc[invalid.index[0], "cp"] = 9

    with pytest.raises(ValueError, match="cp"):
        build_formal_context(invalid, cutpoints)



def test_clinical_reference_cutpoints_and_labels() -> None:
    frame = sample_frame()
    train = frame.iloc[:4]

    cutpoints = fit_clinical_reference_cutpoints(train, fallback_n_bins=3)
    np.testing.assert_array_equal(cutpoints["trestbps"], [120, 130, 140])
    np.testing.assert_array_equal(cutpoints["chol"], [200, 240])

    context = build_formal_context(
        train,
        cutpoints,
        numeric_bin_labels=CLINICAL_BIN_LABELS,
    )

    assert "trestbps__sbp_lt120" in context.columns
    assert "trestbps__sbp_120_129" in context.columns
    assert "trestbps__sbp_130_139" in context.columns
    assert "trestbps__sbp_ge140" in context.columns
    assert "chol__tc_lt200" in context.columns
    assert "chol__tc_200_239" in context.columns
    assert "chol__tc_ge240" in context.columns
    assert set(context.to_numpy().ravel()).issubset({0, 1})


def test_custom_numeric_labels_must_match_number_of_bins() -> None:
    frame = sample_frame()
    cutpoints = fit_quantile_cutpoints(frame.iloc[:4], n_bins=3)

    with pytest.raises(ValueError, match="needs"):
        build_formal_context(
            frame.iloc[:2],
            cutpoints,
            numeric_bin_labels={"age": ("low", "high")},
        )
