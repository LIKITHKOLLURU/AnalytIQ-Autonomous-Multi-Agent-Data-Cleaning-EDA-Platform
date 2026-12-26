
import pandas as pd
import numpy as np


# ==========================================
# 1. BASIC DATASET INFORMATION
# ==========================================

def get_dataset_overview(df):

    overview = {
        "Total Rows": df.shape[0],
        "Total Columns": df.shape[1],
        "Total Missing Values": int(df.isnull().sum().sum()),
        "Duplicate Rows": int(df.duplicated().sum()),
        "Memory Usage (KB)": round(
            df.memory_usage(deep=True).sum() / 1024, 2
        )
    }

    return overview


# ==========================================
# 2. COLUMN INFORMATION
# ==========================================

def get_column_information(df):

    information = []

    for column in df.columns:

        information.append({
            "Column Name": column,
            "Data Type": str(df[column].dtype),
            "Non-Null Count": int(df[column].count()),
            "Missing Count": int(df[column].isnull().sum()),
            "Missing Percentage": round(
                df[column].isnull().mean() * 100, 2
            ),
            "Unique Values": int(df[column].nunique())
        })

    return pd.DataFrame(information)


# ==========================================
# 3. NUMERICAL COLUMN ANALYSIS
# ==========================================

def get_numerical_analysis(df):

    numerical_df = df.select_dtypes(include=np.number)

    if numerical_df.empty:
        return pd.DataFrame()

    return numerical_df.describe().T.round(2)


# ==========================================
# 4. CATEGORICAL COLUMN ANALYSIS
# ==========================================

def get_categorical_analysis(df):

    categorical_df = df.select_dtypes(
        include=["object", "category", "bool"]
    )

    results = []

    for column in categorical_df.columns:

        results.append({
            "Column Name": column,
            "Unique Values": int(df[column].nunique()),
            "Most Frequent Value": (
                str(df[column].mode().iloc[0])
                if not df[column].mode().empty else "N/A"
            ),
            "Most Frequent Count": int(
                df[column].value_counts().iloc[0]
            ) if not df[column].value_counts().empty else 0
        })

    return pd.DataFrame(results)


# ==========================================
# 5. MISSING VALUE ANALYSIS
# ==========================================

def get_missing_value_analysis(df):

    missing = pd.DataFrame({
        "Column": df.columns,
        "Missing Values": df.isnull().sum().values,
        "Missing Percentage": (
            df.isnull().mean().values * 100
        ).round(2)
    })

    return missing[missing["Missing Values"] > 0].sort_values(
        by="Missing Percentage",
        ascending=False
    )


# ==========================================
# 6. DUPLICATE ANALYSIS
# ==========================================

def get_duplicate_analysis(df):

    total_duplicates = int(df.duplicated().sum())

    return {
        "Total Duplicate Rows": total_duplicates,
        "Duplicate Percentage": round(
            (total_duplicates / len(df)) * 100, 2
        ) if len(df) > 0 else 0
    }


# ==========================================
# 7. COMPLETE PROFILING FUNCTION
# ==========================================

def generate_dataset_profile(df):

    profile = {

        "overview": get_dataset_overview(df),

        "columns": get_column_information(df),

        "numerical": get_numerical_analysis(df),

        "categorical": get_categorical_analysis(df),

        "missing": get_missing_value_analysis(df),

        "duplicates": get_duplicate_analysis(df)

    }

    return profile
