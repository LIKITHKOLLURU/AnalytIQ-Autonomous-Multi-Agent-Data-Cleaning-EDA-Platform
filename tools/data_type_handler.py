
import pandas as pd
import numpy as np

# ==========================================
# 1. DETECT CURRENT DATA TYPES
# ==========================================

def detect_data_types(df):

    information = []

    for column in df.columns:

        information.append({
            "Column": column,
            "Current Data Type": str(df[column].dtype),
            "Non-Null Values": int(df[column].count()),
            "Unique Values": int(df[column].nunique())
        })

    return pd.DataFrame(information)

# ==========================================
# 2. DETECT POSSIBLE NUMERIC COLUMNS
# ==========================================

def detect_numeric_candidates(df):

    candidates = []

    for column in df.select_dtypes(
        include=["object", "string"]
    ).columns:

        converted = pd.to_numeric(
            df[column],
            errors="coerce"
        )

        original_non_null = df[column].notna().sum()

        if original_non_null == 0:
            continue

        numeric_percentage = (
            converted.notna().sum() / original_non_null
        ) * 100

        if numeric_percentage >= 80:

            candidates.append({
                "Column": column,
                "Numeric Percentage": round(
                    numeric_percentage, 2
                )
            })

    return pd.DataFrame(candidates)

# ==========================================
# 3. DETECT POSSIBLE DATE COLUMNS
# ==========================================

def detect_date_candidates(df):

    candidates = []

    for column in df.select_dtypes(
        include=["object", "string"]
    ).columns:

        converted = pd.to_datetime(
            df[column],
            errors="coerce",
            format="mixed"
        )

        original_non_null = df[column].notna().sum()

        if original_non_null == 0:
            continue

        date_percentage = (
            converted.notna().sum() / original_non_null
        ) * 100

        if date_percentage >= 80:

            candidates.append({
                "Column": column,
                "Date Percentage": round(
                    date_percentage, 2
                )
            })

    return pd.DataFrame(candidates)

# ==========================================
# 4. CONVERT DATA TYPES
# ==========================================

def convert_data_type(df, column, target_type):

    cleaned_df = df.copy()

    if target_type == "Integer":

        converted = pd.to_numeric(
            cleaned_df[column],
            errors="coerce"
        )

        cleaned_df[column] = converted.astype("Int64")

    elif target_type == "Float":

        cleaned_df[column] = pd.to_numeric(
            cleaned_df[column],
            errors="coerce"
        )

    elif target_type == "String":

        cleaned_df[column] = cleaned_df[column].astype(
            "string"
        )

    elif target_type == "Category":

        cleaned_df[column] = cleaned_df[column].astype(
            "category"
        )

    elif target_type == "Date":

        cleaned_df[column] = pd.to_datetime(
            cleaned_df[column],
            errors="coerce",
            format="mixed"
        )

    elif target_type == "Boolean":

        mapping = {
            "true": True,
            "false": False,
            "1": True,
            "0": False,
            "yes": True,
            "no": False
        }

        converted = cleaned_df[column].astype(
            "string"
        ).str.strip().str.lower().map(mapping)

        cleaned_df[column] = converted.astype("boolean")

    else:

        raise ValueError("Unsupported data type")

    return cleaned_df

# ==========================================
# 5. GENERATE DATA TYPE REPORT
# ==========================================

def generate_data_type_report(df):

    current_types = detect_data_types(df)

    numeric_candidates = detect_numeric_candidates(df)

    date_candidates = detect_date_candidates(df)

    return {
        "current_types": current_types,
        "numeric_candidates": numeric_candidates,
        "date_candidates": date_candidates
    }