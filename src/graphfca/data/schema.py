"""Column definitions for the processed Cleveland Heart Disease data."""

TARGET_COLUMN = "num"

FEATURE_COLUMNS = [
    "age",
    "sex",
    "cp",
    "trestbps",
    "chol",
    "fbs",
    "restecg",
    "thalach",
    "exang",
    "oldpeak",
    "slope",
    "ca",
    "thal",
]

NUMERIC_COLUMNS = ["age", "trestbps", "chol", "thalach", "oldpeak"]
BINARY_CATEGORICAL_COLUMNS = ["sex", "fbs", "exang"]
NOMINAL_CATEGORICAL_COLUMNS = ["cp", "restecg", "thal"]
ORDINAL_CATEGORICAL_COLUMNS = ["slope", "ca"]


def make_binary_target(num):
    """Map 0 to no disease and values 1 to 4 to disease present."""
    return (num.astype(int) > 0).astype("int8")
