
import pandas as pd
import numpy as np


# ==========================================
# 1. DETECT MISSING VALUES
# ==========================================

def detect_missing_values(df):

    result = pd.DataFrame({
        "Column": df.columns,
        "Missing Count": df.isnull().sum().values,
        "Missing Percentage": (
            df.isnull().mean().values * 100
        ).round(2)
    })

    return result[result["Missing Count"] > 0]


# ==========================================
# 2. HANDLE MISSING VALUES
# ==========================================

def handle_missing_values(df, strategies):

    cleaned_df = df.copy()

    cleaning_log = []

    for column, strategy in strategies.items():

        if column not in cleaned_df.columns:
            continue

        missing_before = int(cleaned_df[column].isnull().sum())

        if missing_before == 0:
            continue

        if strategy == "Mean":

            if pd.api.types.is_numeric_dtype(cleaned_df[column]):
                value = cleaned_df[column].mean()
                cleaned_df[column] = cleaned_df[column].fillna(value)

            else:
                continue

        elif strategy == "Median":

            if pd.api.types.is_numeric_dtype(cleaned_df[column]):
                value = cleaned_df[column].median()
                cleaned_df[column] = cleaned_df[column].fillna(value)

            else:
                continue

        elif strategy == "Mode":

            modes = cleaned_df[column].mode(dropna=True)

            if not modes.empty:
                value = modes.iloc[0]
                cleaned_df[column] = cleaned_df[column].fillna(value)

            else:
                continue

        elif strategy == "Forward Fill":

            cleaned_df[column] = cleaned_df[column].ffill()

        elif strategy == "Backward Fill":

            cleaned_df[column] = cleaned_df[column].bfill()

        elif strategy == "Constant":

            if pd.api.types.is_numeric_dtype(cleaned_df[column]):
                cleaned_df[column] = cleaned_df[column].fillna(0)
            else:
                cleaned_df[column] = cleaned_df[column].fillna("Unknown")

        missing_after = int(cleaned_df[column].isnull().sum())

        cleaning_log.append({
            "Column": column,
            "Strategy": strategy,
            "Missing Before": missing_before,
            "Missing After": missing_after,
            "Values Filled": missing_before - missing_after
        })

    return cleaned_df, pd.DataFrame(cleaning_log)


# ==========================================
# 3. MISSING VALUE SUMMARY
# ==========================================

def missing_value_summary(original_df, cleaned_df):

    before = int(original_df.isnull().sum().sum())
    after = int(cleaned_df.isnull().sum().sum())

    return {
        "Missing Values Before": before,
        "Missing Values After": after,
        "Total Values Filled": before - after
    }

# ==========================================
# 4. DETECT DUPLICATE RECORDS
# ==========================================

def detect_duplicates(df):

    duplicate_mask = df.duplicated(keep="first")

    duplicate_rows = df[duplicate_mask]

    total_duplicates = int(duplicate_mask.sum())

    duplicate_percentage = (
        round((total_duplicates / len(df)) * 100, 2)
        if len(df) > 0 else 0
    )

    return {
        "duplicate_rows": duplicate_rows,
        "total_duplicates": total_duplicates,
        "duplicate_percentage": duplicate_percentage
    }


# ==========================================
# 5. REMOVE DUPLICATE RECORDS
# ==========================================

def remove_duplicates(df, keep="first"):

    original_count = len(df)

    cleaned_df = df.drop_duplicates(
        keep=keep
    ).reset_index(drop=True)

    removed_count = original_count - len(cleaned_df)

    cleaning_log = {
        "Original Rows": original_count,
        "Rows After Cleaning": len(cleaned_df),
        "Duplicates Removed": removed_count,
        "Duplicate Percentage": round(
            (removed_count / original_count) * 100, 2
        ) if original_count > 0 else 0
    }

    return cleaned_df, cleaning_log

# ==========================================
# 6. DETECT OUTLIERS USING IQR
# ==========================================

def detect_outliers_iqr(df, column):

    data = pd.to_numeric(df[column], errors="coerce").dropna()

    if data.empty:
        return {
            "outlier_indices": [],
            "lower_bound": None,
            "upper_bound": None,
            "outlier_count": 0
        }

    q1 = data.quantile(0.25)
    q3 = data.quantile(0.75)

    iqr = q3 - q1

    lower_bound = q1 - 1.5 * iqr
    upper_bound = q3 + 1.5 * iqr

    mask = (
        pd.to_numeric(df[column], errors="coerce").lt(lower_bound)
        | pd.to_numeric(df[column], errors="coerce").gt(upper_bound)
    )

    return {
        "outlier_indices": df.index[mask].tolist(),
        "lower_bound": round(float(lower_bound), 2),
        "upper_bound": round(float(upper_bound), 2),
        "outlier_count": int(mask.sum())
    }


# ==========================================
# 7. DETECT OUTLIERS USING Z-SCORE
# ==========================================

def detect_outliers_zscore(df, column, threshold=3):

    data = pd.to_numeric(df[column], errors="coerce")

    mean = data.mean()
    std = data.std()

    if pd.isna(std) or std == 0:
        return {
            "outlier_indices": [],
            "outlier_count": 0
        }

    z_scores = (data - mean) / std

    mask = z_scores.abs() > threshold

    return {
        "outlier_indices": df.index[mask].tolist(),
        "outlier_count": int(mask.sum())
    }


# ==========================================
# 8. OUTLIER TREATMENT - CAPPING
# ==========================================

def cap_outliers_iqr(df, column):

    cleaned_df = df.copy()

    result = detect_outliers_iqr(cleaned_df, column)

    if result["lower_bound"] is None:
        return cleaned_df

    numeric_data = pd.to_numeric(
        cleaned_df[column],
        errors="coerce"
    )

    cleaned_df[column] = numeric_data.clip(
        lower=result["lower_bound"],
        upper=result["upper_bound"]
    )

    return cleaned_df


# ==========================================
# 9. OUTLIER TREATMENT - REMOVAL
# ==========================================

def remove_outliers_iqr(df, column):

    cleaned_df = df.copy()

    result = detect_outliers_iqr(cleaned_df, column)

    outlier_indices = result["outlier_indices"]

    cleaned_df = cleaned_df.drop(
        index=outlier_indices
    ).reset_index(drop=True)

    return cleaned_df, {
        "Column": column,
        "Original Rows": len(df),
        "Outliers Removed": len(outlier_indices),
        "Remaining Rows": len(cleaned_df)
    }
