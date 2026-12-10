"""Build binary formal contexts for the Cleveland Heart Disease dataset."""

from collections.abc import Mapping, Sequence

import numpy as np
import pandas as pd


NUMERIC_COLUMNS = ("age", "trestbps", "chol", "thalach", "oldpeak")

BINARY_ATTRIBUTES = {
    "sex": ("sex__male", 1),
    "fbs": ("fbs__above_120", 1),
    "exang": ("exang__yes", 1),
}

NOMINAL_LEVELS = {
    "cp": {
        1: "typical_angina",
        2: "atypical_angina",
        3: "non_anginal_pain",
        4: "asymptomatic",
    },
    "restecg": {
        0: "normal",
        1: "st_t_wave_abnormality",
        2: "left_ventricular_hypertrophy",
    },
    "thal": {
        3: "normal",
        6: "fixed_defect",
        7: "reversible_defect",
    },
}

ORDINAL_LEVELS = {
    "slope": {
        1: "upsloping",
        2: "flat",
        3: "downsloping",
    },
    "ca": {
        0: "zero_vessels",
        1: "one_vessel",
        2: "two_vessels",
        3: "three_vessels",
    },
}

MISSING_INDICATOR_COLUMNS = {"ca", "thal"}


def _check_columns(frame: pd.DataFrame, columns: Sequence[str]) -> None:
    missing = sorted(set(columns) - set(frame.columns))
    if missing:
        raise ValueError(f"Missing required columns: {missing}")


def fit_quantile_cutpoints(
    frame: pd.DataFrame,
    n_bins: int = 3,
    numeric_columns: Sequence[str] = NUMERIC_COLUMNS,
) -> dict[str, np.ndarray]:
    """Fit numeric cutpoints on the supplied training records only.

    Duplicate quantile boundaries are removed. A feature can therefore end up
    with fewer bins than requested when many records share the same values.
    """
    if not isinstance(n_bins, int) or isinstance(n_bins, bool) or n_bins < 2:
        raise ValueError("n_bins must be an integer greater than or equal to 2")

    _check_columns(frame, numeric_columns)
    cutpoints: dict[str, np.ndarray] = {}

    for column in numeric_columns:
        values = pd.to_numeric(frame[column], errors="coerce")

        if values.isna().any():
            raise ValueError(
                f"{column} contains missing or non-numeric values. "
                "Handle missing values using training-fold data before binning."
            )

        array = values.to_numpy(dtype=float)
        if not np.isfinite(array).all():
            raise ValueError(f"{column} contains infinite values")

        quantiles = np.quantile(array, np.linspace(0, 1, n_bins + 1))
        unique_boundaries = np.unique(quantiles)
        cutpoints[column] = unique_boundaries[1:-1].astype(float)

    return cutpoints


def _numeric_block(
    frame: pd.DataFrame,
    cutpoints: Mapping[str, np.ndarray],
    numeric_columns: Sequence[str],
) -> pd.DataFrame:
    _check_columns(frame, numeric_columns)
    missing_cutpoints = sorted(set(numeric_columns) - set(cutpoints))
    if missing_cutpoints:
        raise ValueError(f"Cutpoints are missing for: {missing_cutpoints}")

    columns: dict[str, np.ndarray] = {}

    for feature in numeric_columns:
        values = pd.to_numeric(frame[feature], errors="coerce")

        if values.isna().any():
            raise ValueError(f"{feature} contains missing or non-numeric values")

        array = values.to_numpy(dtype=float)
        if not np.isfinite(array).all():
            raise ValueError(f"{feature} contains infinite values")

        edges = np.asarray(cutpoints[feature], dtype=float)
        if edges.ndim != 1 or not np.isfinite(edges).all():
            raise ValueError(f"Invalid cutpoints for {feature}")
        if len(edges) > 1 and not np.all(np.diff(edges) > 0):
            raise ValueError(f"Cutpoints for {feature} must be strictly increasing")

        bin_codes = np.searchsorted(edges, array, side="right")
        for bin_number in range(len(edges) + 1):
            columns[f"{feature}__q{bin_number + 1}"] = (
                bin_codes == bin_number
            ).astype("uint8")

    return pd.DataFrame(columns, index=frame.index)


def _binary_block(frame: pd.DataFrame) -> pd.DataFrame:
    _check_columns(frame, BINARY_ATTRIBUTES)
    columns: dict[str, np.ndarray] = {}

    for feature, (attribute, positive_value) in BINARY_ATTRIBUTES.items():
        values = pd.to_numeric(frame[feature], errors="coerce")
        if values.isna().any() or not values.isin([0, 1]).all():
            raise ValueError(f"{feature} must contain only 0 and 1 without missing values")
        columns[attribute] = (values == positive_value).to_numpy(dtype="uint8")

    return pd.DataFrame(columns, index=frame.index)


def _nominal_block(frame: pd.DataFrame) -> pd.DataFrame:
    _check_columns(frame, NOMINAL_LEVELS)
    columns: dict[str, np.ndarray] = {}

    for feature, levels in NOMINAL_LEVELS.items():
        values = pd.to_numeric(frame[feature], errors="coerce")
        if values.isna().any() and feature not in MISSING_INDICATOR_COLUMNS:
            raise ValueError(f"{feature} contains missing values")
        valid = values.isna() | values.isin(levels)
        if not valid.all():
            unknown = sorted(values.loc[~valid].unique().tolist())
            raise ValueError(f"Unexpected values in {feature}: {unknown}")

        for value, label in levels.items():
            columns[f"{feature}__{label}"] = (
                values == value
            ).to_numpy(dtype="uint8")

        if feature in MISSING_INDICATOR_COLUMNS:
            columns[f"{feature}__missing"] = values.isna().to_numpy(dtype="uint8")

    return pd.DataFrame(columns, index=frame.index)


def _ordinal_block(
    frame: pd.DataFrame,
    ordinal_encoding: str,
) -> pd.DataFrame:
    _check_columns(frame, ORDINAL_LEVELS)
    if ordinal_encoding not in {"onehot", "cumulative"}:
        raise ValueError("ordinal_encoding must be 'onehot' or 'cumulative'")

    columns: dict[str, np.ndarray] = {}

    for feature, levels in ORDINAL_LEVELS.items():
        values = pd.to_numeric(frame[feature], errors="coerce")
        if values.isna().any() and feature not in MISSING_INDICATOR_COLUMNS:
            raise ValueError(f"{feature} contains missing values")
        valid = values.isna() | values.isin(levels)
        if not valid.all():
            unknown = sorted(values.loc[~valid].unique().tolist())
            raise ValueError(f"Unexpected values in {feature}: {unknown}")

        if ordinal_encoding == "onehot":
            for value, label in levels.items():
                columns[f"{feature}__{label}"] = (
                    values == value
                ).to_numpy(dtype="uint8")
        else:
            ordered_values = list(levels)
            for threshold in ordered_values[1:]:
                columns[f"{feature}__at_least_{threshold}"] = (
                    values >= threshold
                ).fillna(False).to_numpy(dtype="uint8")

        if feature in MISSING_INDICATOR_COLUMNS:
            columns[f"{feature}__missing"] = values.isna().to_numpy(dtype="uint8")

    return pd.DataFrame(columns, index=frame.index)


def build_formal_context(
    frame: pd.DataFrame,
    cutpoints: Mapping[str, np.ndarray],
    ordinal_encoding: str = "onehot",
    numeric_columns: Sequence[str] = NUMERIC_COLUMNS,
) -> pd.DataFrame:
    """Convert records into a binary object-by-attribute incidence matrix.

    The target must not be passed to this function. Numeric cutpoints should
    be fitted on the corresponding training fold and reused for validation
    and test records.
    """
    _check_columns(
        frame,
        list(numeric_columns)
        + list(BINARY_ATTRIBUTES)
        + list(NOMINAL_LEVELS)
        + list(ORDINAL_LEVELS),
    )

    context = pd.concat(
        [
            _numeric_block(frame, cutpoints, numeric_columns),
            _binary_block(frame),
            _nominal_block(frame),
            _ordinal_block(frame, ordinal_encoding),
        ],
        axis=1,
    )

    if context.columns.duplicated().any():
        duplicates = context.columns[context.columns.duplicated()].tolist()
        raise ValueError(f"Duplicate attribute names: {duplicates}")

    return context.astype("uint8")
