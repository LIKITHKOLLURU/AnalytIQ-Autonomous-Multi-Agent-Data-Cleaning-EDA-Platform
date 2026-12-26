
import pandas as pd
from io import BytesIO


# ==========================================
# 1. EXPORT DATASET AS CSV
# ==========================================

def export_csv(df):

    return df.to_csv(index=False).encode("utf-8")


# ==========================================
# 2. EXPORT DATASET AS EXCEL
# ==========================================

def export_excel(df):

    output = BytesIO()

    with pd.ExcelWriter(
        output,
        engine="openpyxl"
    ) as writer:

        df.to_excel(
            writer,
            sheet_name="Cleaned Dataset",
            index=False
        )

    output.seek(0)

    return output.getvalue()


# ==========================================
# 3. EXPORT MULTIPLE REPORTS TO EXCEL
# ==========================================

def export_analysis_report(profile, statistics, correlation):

    output = BytesIO()

    with pd.ExcelWriter(
        output,
        engine="openpyxl"
    ) as writer:

        # Dataset overview

        overview = pd.DataFrame(
            list(profile["overview"].items()),
            columns=["Metric", "Value"]
        )

        overview.to_excel(
            writer,
            sheet_name="Dataset Overview",
            index=False
        )

        # Column information

        profile["columns"].to_excel(
            writer,
            sheet_name="Column Information",
            index=False
        )

        # Missing value report

        profile["missing"].to_excel(
            writer,
            sheet_name="Missing Values",
            index=False
        )

        # Statistical report

        for name, data in statistics.items():

            if isinstance(data, pd.DataFrame):

                data.to_excel(
                    writer,
                    sheet_name=name[:31]
                )

        # Correlation reports

        for name in ["pearson", "spearman", "kendall"]:

            data = correlation.get(name)

            if isinstance(data, pd.DataFrame):

                data.to_excel(
                    writer,
                    sheet_name=name.capitalize()[:31]
                )

        # Strong correlations

        correlation["strong_correlations"].to_excel(
            writer,
            sheet_name="Strong Correlations",
            index=False
        )

    output.seek(0)

    return output.getvalue()


# ==========================================
# 4. GENERATE CLEANING SUMMARY
# ==========================================

def generate_cleaning_summary(original_df, cleaned_df):

    summary = {
        "Original Rows": len(original_df),
        "Cleaned Rows": len(cleaned_df),
        "Original Columns": len(original_df.columns),
        "Cleaned Columns": len(cleaned_df.columns),
        "Missing Values Before": int(
            original_df.isnull().sum().sum()
        ),
        "Missing Values After": int(
            cleaned_df.isnull().sum().sum()
        ),
        "Duplicates Before": int(
            original_df.duplicated().sum()
        ),
        "Duplicates After": int(
            cleaned_df.duplicated().sum()
        )
    }

    return pd.DataFrame(
        list(summary.items()),
        columns=["Metric", "Value"]
    )


# ==========================================
# 5. EXPORT CLEANING SUMMARY TO EXCEL
# ==========================================

def export_cleaning_summary(summary):

    output = BytesIO()

    with pd.ExcelWriter(
        output,
        engine="openpyxl"
    ) as writer:

        summary.to_excel(
            writer,
            sheet_name="Cleaning Summary",
            index=False
        )

    output.seek(0)

    return output.getvalue()
