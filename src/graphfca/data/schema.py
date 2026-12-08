"""Column definitions for the processed Cleveland Heart Disease dataset.

This module describes the raw fields only. It does not fit preprocessing
parameters; imputers and binning thresholds must be fitted per training fold.
"""

TARGET_COLUMN = "num"

FEATURE_COLUMNS = [
    "age", "sex", "cp", "trestbps", "chol", "fbs", "restecg",
    "thalach", "exang", "oldpeak", "slope", "ca", "thal",
]

NUMERIC_COLUMNS = ["age", "trestbps", "chol", "thalach", "oldpeak"]
BINARY_CATEGORICAL_COLUMNS = ["sex", "fbs", "exang"]
NOMINAL_CATEGORICAL_COLUMNS = ["cp", "restecg", "thal"]
ORDINAL_CATEGORICAL_COLUMNS = ["slope", "ca"]

# UCI's historical benchmark formulation: 0 = no disease, 1..4 = disease.
def make_binary_target(num):
    """Map the original 0..4 target to absence/presence of heart disease."""
    return (num.astype(int) > 0).astype("int8")
