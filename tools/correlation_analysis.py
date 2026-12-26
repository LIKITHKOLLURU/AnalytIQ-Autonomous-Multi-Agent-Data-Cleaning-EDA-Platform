
import pandas as pd
import numpy as np


# ==========================================
# 1. PREPARE NUMERICAL DATA
# ==========================================

def prepare_numerical_data(df):

    numerical_df = df.select_dtypes(
        include=np.number
    ).copy()

    # Remove columns with no variation
    numerical_df = numerical_df.loc[
        :, numerical_df.nunique(dropna=True) > 1
    ]

    return numerical_df


# ==========================================
# 2. PEARSON CORRELATION
# ==========================================

def calculate_pearson_correlation(df):

    numerical_df = prepare_numerical_data(df)

    if numerical_df.shape[1] < 2:
        return pd.DataFrame()

    return numerical_df.corr(
        method="pearson"
    ).round(3)


# ==========================================
# 3. SPEARMAN CORRELATION
# ==========================================

def calculate_spearman_correlation(df):

    numerical_df = prepare_numerical_data(df)

    if numerical_df.shape[1] < 2:
        return pd.DataFrame()

    return numerical_df.corr(
        method="spearman"
    ).round(3)


# ==========================================
# 4. KENDALL CORRELATION
# ==========================================

def calculate_kendall_correlation(df):

    numerical_df = prepare_numerical_data(df)

    if numerical_df.shape[1] < 2:
        return pd.DataFrame()

    return numerical_df.corr(
        method="kendall"
    ).round(3)


# ==========================================
# 5. IDENTIFY STRONG CORRELATIONS
# ==========================================

def identify_strong_correlations(
    correlation_matrix,
    threshold=0.7
):

    if correlation_matrix.empty:
        return pd.DataFrame(
            columns=["Variable 1", "Variable 2", "Correlation"]
        )

    results = []

    columns = correlation_matrix.columns

    for i in range(len(columns)):

        for j in range(i + 1, len(columns)):

            value = correlation_matrix.iloc[i, j]

            if pd.notna(value) and abs(value) >= threshold:

                results.append({
                    "Variable 1": columns[i],
                    "Variable 2": columns[j],
                    "Correlation": value
                })

    return pd.DataFrame(results)


# ==========================================
# 6. COMPLETE CORRELATION REPORT
# ==========================================

def generate_correlation_report(df):

    pearson = calculate_pearson_correlation(df)

    spearman = calculate_spearman_correlation(df)

    kendall = calculate_kendall_correlation(df)

    strong = identify_strong_correlations(
        pearson,
        threshold=0.7
    )

    return {
        "pearson": pearson,
        "spearman": spearman,
        "kendall": kendall,
        "strong_correlations": strong
    }
