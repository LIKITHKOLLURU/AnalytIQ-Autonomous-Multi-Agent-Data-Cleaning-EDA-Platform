
from datetime import datetime
import pandas as pd
import numpy as np

from services.database_service import insert_document


# Convert Pandas and NumPy objects into
# MongoDB-compatible Python objects
def make_serializable(value):

    if isinstance(value, pd.DataFrame):

        return [
            make_serializable(row)
            for row in value.to_dict(orient="records")
        ]

    if isinstance(value, pd.Series):

        return make_serializable(value.to_dict())

    if isinstance(value, dict):

        return {
            str(key): make_serializable(val)
            for key, val in value.items()
        }

    if isinstance(value, (list, tuple)):

        return [
            make_serializable(item)
            for item in value
        ]

    if isinstance(value, np.generic):

        return make_serializable(value.item())

    if isinstance(value, pd.Timestamp):

        return value.to_pydatetime()

    if value is pd.NaT:

        return None

    if isinstance(value, float) and not np.isfinite(value):

        return None

    return value


# Save dataset information
def save_dataset_information(df, dataset_name):

    data = {

        "dataset_name": dataset_name,

        "total_rows": int(df.shape[0]),

        "total_columns": int(df.shape[1]),

        "missing_values": int(df.isnull().sum().sum()),

        "column_names": df.columns.tolist(),

        "status": "analysis_completed",

        "created_at": datetime.now()
    }

    return insert_document(
        "datasets",
        make_serializable(data)
    )


# Save cleaning history
def save_cleaning_history(
    dataset_id,
    cleaning_result
):

    data = {

        "dataset_id": dataset_id,

        "cleaning_log": make_serializable(
            cleaning_result.get("cleaning_log", [])
        ),

        "outlier_log": make_serializable(
            cleaning_result.get("outlier_log", [])
        ),

        "duplicate_count": int(
            cleaning_result.get("duplicate_count", 0)
        ),

        "created_at": datetime.now()
    }

    return insert_document(
        "cleaning_history",
        data
    )


# Save EDA results
def save_eda_report(
    dataset_id,
    eda_result,
    report_result
):

    data = {

        "dataset_id": dataset_id,

        "statistical_results": make_serializable(
            eda_result.get("statistical_report", {})
        ),

        "correlation_results": make_serializable(
            eda_result.get("correlation_report", {})
        ),

        "ai_insights": make_serializable(
            eda_result.get("ai_insights", "")
        ),

        "final_report": make_serializable(
            report_result.get("report", {})
        ),

        "created_at": datetime.now()
    }

    return insert_document(
        "eda_reports",
        data
    )


# Save email activity

def save_email_log(
    dataset_id,
    email_result,
    recipient=""
):

    smtp_result = email_result.get(
        "smtp_result", {}
    )

    data = {
        "dataset_id": dataset_id,

        "recipient": recipient,

        "subject": email_result.get(
            "email_subject", ""
        ),

        "email_body": email_result.get(
            "email_body", ""
        ),

        "attachments": make_serializable(
            email_result.get(
                "validated_attachments", []
            )
        ),

        "status": email_result.get(
            "status", "failed"
        ),

        "smtp_result": make_serializable(
            smtp_result
        ),

        "error": email_result.get(
            "error", ""
        ),

        "created_at": datetime.now()
    }

    return insert_document(
        "email_logs",
        data
    )
