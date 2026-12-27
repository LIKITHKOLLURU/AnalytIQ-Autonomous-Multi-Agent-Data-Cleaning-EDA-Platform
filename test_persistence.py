
import pandas as pd

from services.persistence_service import (
    save_dataset_information,
    save_cleaning_history,
    save_eda_report,
    save_email_log
)


# Sample dataset
df = pd.DataFrame({

    "Name": ["John", "David", "Alice"],

    "Age": [25, 30, 22],

    "Salary": [30000, 45000, 25000]

})


# Sample cleaning result
cleaning_result = {

    "cleaning_log": pd.DataFrame({

        "Column": ["Age"],

        "Strategy": ["Median"]

    }),

    "outlier_log": pd.DataFrame({

        "Column": ["Salary"],

        "Treatment": ["IQR Capping"]

    }),

    "duplicate_count": 2

}


# Sample EDA result
eda_result = {

    "statistical_report": {

        "mean_age": 25.67,

        "mean_salary": 33333.33

    },

    "correlation_report": {

        "strong_correlations": []

    },

    "ai_insights": "Sample AI-generated insights."

}


# Sample report result
report_result = {

    "report": {

        "report_title": "AutoData AI Analysis Report"

    }

}


# Sample email result
email_result = {

    "recipient": "test@example.com",

    "email_subject": "AutoData AI Report",

    "email_body": "Your report is ready.",

    "validated_attachments": []

}


# 1. Save dataset
print("\n--- SAVING DATASET ---")

dataset_id = save_dataset_information(
    df,
    "sample_employee.csv"
)

print("Dataset ID:", dataset_id)


if dataset_id:

    # 2. Save cleaning history
    print("\n--- SAVING CLEANING HISTORY ---")

    cleaning_id = save_cleaning_history(
        dataset_id,
        cleaning_result
    )

    print("Cleaning ID:", cleaning_id)


    # 3. Save EDA report
    print("\n--- SAVING EDA REPORT ---")

    eda_id = save_eda_report(
        dataset_id,
        eda_result,
        report_result
    )

    print("EDA Report ID:", eda_id)


    # 4. Save email log
    print("\n--- SAVING EMAIL LOG ---")

    email_id = save_email_log(
        dataset_id,
        email_result
    )

    print("Email Log ID:", email_id)


    print("\nPERSISTENCE TEST COMPLETED!")

else:

    print("Dataset storage failed!")
