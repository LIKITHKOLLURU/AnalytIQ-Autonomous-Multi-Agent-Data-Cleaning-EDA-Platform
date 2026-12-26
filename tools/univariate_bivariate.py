
import pandas as pd
import numpy as np


# ==========================================
# 1. UNIVARIATE NUMERICAL ANALYSIS
# ==========================================

def numerical_univariate_analysis(df, column):

    data = pd.to_numeric(
        df[column],
        errors="coerce"
    ).dropna()

    if data.empty:
        return {}

    result = {
        "Mean": round(data.mean(), 2),
        "Median": round(data.median(), 2),
        "Mode": round(data.mode().iloc[0], 2),
        "Minimum": round(data.min(), 2),
        "Maximum": round(data.max(), 2),
        "Standard Deviation": round(data.std(), 2),
        "Skewness": round(data.skew(), 2),
        "Kurtosis": round(data.kurt(), 2)
    }

    return result


# ==========================================
# 2. UNIVARIATE CATEGORICAL ANALYSIS
# ==========================================

def categorical_univariate_analysis(df, column):

    frequency = df[column].value_counts(
        dropna=False
    )

    percentage = df[column].value_counts(
        normalize=True,
        dropna=False
    ) * 100

    result = pd.DataFrame({
        "Frequency": frequency,
        "Percentage": percentage.round(2)
    })

    return result


# ==========================================
# 3. BIVARIATE NUMERICAL ANALYSIS
# ==========================================

def numerical_bivariate_analysis(df, x_column, y_column):

    data = df[[x_column, y_column]].copy()

    data[x_column] = pd.to_numeric(
        data[x_column],
        errors="coerce"
    )

    data[y_column] = pd.to_numeric(
        data[y_column],
        errors="coerce"
    )

    data = data.dropna()

    if len(data) < 2:
        return {}

    return {
        "Correlation": round(
            data[x_column].corr(data[y_column]), 3
        ),
        "Covariance": round(
            data[x_column].cov(data[y_column]), 3
        )
    }


# ==========================================
# 4. CATEGORICAL + NUMERICAL ANALYSIS
# ==========================================

def categorical_numerical_analysis(
    df,
    categorical_column,
    numerical_column
):

    data = df[[categorical_column, numerical_column]].copy()

    data[numerical_column] = pd.to_numeric(
        data[numerical_column],
        errors="coerce"
    )

    result = data.groupby(
        categorical_column,
        dropna=False
    )[numerical_column].agg(
        ["count", "mean", "median", "min", "max"]
    ).round(2)

    return result


# ==========================================
# 5. CATEGORICAL + CATEGORICAL ANALYSIS
# ==========================================

def categorical_bivariate_analysis(
    df,
    first_column,
    second_column
):

    result = pd.crosstab(
        df[first_column],
        df[second_column],
        margins=True,
        dropna=False
    )

    return result


# ==========================================
# 6. GET COLUMN TYPES
# ==========================================

def get_column_types(df):

    numerical = df.select_dtypes(
        include=np.number
    ).columns.tolist()

    categorical = df.select_dtypes(
        include=["object", "category", "bool", "string"]
    ).columns.tolist()

    return numerical, categorical
