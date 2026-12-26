
import pandas as pd
import numpy as np


# ==========================================
# 1. BASIC DESCRIPTIVE STATISTICS
# ==========================================

def calculate_descriptive_statistics(df):

    numerical_df = df.select_dtypes(include=np.number)

    if numerical_df.empty:
        return pd.DataFrame()

    statistics = numerical_df.describe().T

    statistics["Range"] = (
        statistics["max"] - statistics["min"]
    )

    statistics["Variance"] = numerical_df.var()

    statistics["Standard Deviation"] = numerical_df.std()

    statistics["Skewness"] = numerical_df.skew()

    statistics["Kurtosis"] = numerical_df.kurt()

    statistics["Mode"] = numerical_df.mode().iloc[0]

    return statistics.round(3)


# ==========================================
# 2. CENTRAL TENDENCY MEASURES
# ==========================================

def calculate_central_tendency(df):

    numerical_df = df.select_dtypes(include=np.number)

    results = []

    for column in numerical_df.columns:

        results.append({
            "Column": column,
            "Mean": numerical_df[column].mean(),
            "Median": numerical_df[column].median(),
            "Mode": (
                numerical_df[column].mode().iloc[0]
                if not numerical_df[column].mode().empty
                else np.nan
            )
        })

    return pd.DataFrame(results).round(3)


# ==========================================
# 3. DISPERSION MEASURES
# ==========================================

def calculate_dispersion(df):

    numerical_df = df.select_dtypes(include=np.number)

    results = []

    for column in numerical_df.columns:

        results.append({
            "Column": column,
            "Minimum": numerical_df[column].min(),
            "Maximum": numerical_df[column].max(),
            "Range": (
                numerical_df[column].max()
                - numerical_df[column].min()
            ),
            "Variance": numerical_df[column].var(),
            "Standard Deviation": numerical_df[column].std()
        })

    return pd.DataFrame(results).round(3)


# ==========================================
# 4. DISTRIBUTION ANALYSIS
# ==========================================

def calculate_distribution(df):

    numerical_df = df.select_dtypes(include=np.number)

    results = []

    for column in numerical_df.columns:

        results.append({
            "Column": column,
            "Skewness": numerical_df[column].skew(),
            "Kurtosis": numerical_df[column].kurt()
        })

    return pd.DataFrame(results).round(3)


# ==========================================
# 5. CATEGORICAL STATISTICS
# ==========================================

def calculate_categorical_statistics(df):

    categorical_df = df.select_dtypes(
        include=["object", "category", "bool", "string"]
    )

    results = []

    for column in categorical_df.columns:

        frequency = df[column].value_counts(dropna=False)

        if frequency.empty:
            continue

        results.append({
            "Column": column,
            "Unique Values": df[column].nunique(),
            "Most Frequent Value": frequency.index[0],
            "Most Frequent Count": frequency.iloc[0]
        })

    return pd.DataFrame(results)


# ==========================================
# 6. COMPLETE STATISTICAL REPORT
# ==========================================

def generate_statistical_report(df):

    report = {

        "descriptive": calculate_descriptive_statistics(df),

        "central_tendency": calculate_central_tendency(df),

        "dispersion": calculate_dispersion(df),

        "distribution": calculate_distribution(df),

        "categorical": calculate_categorical_statistics(df)

    }

    return report
