from agents.email_agent import run_email_agent


# Sample report
sample_report = {

    "REPORT_TITLE": "AutoData AI - Dataset Analysis Report",

    "DATASET_INFORMATION": {
        "Total Rows": 100,
        "Total Columns": 5,
        "Missing Values": 10
    },

    "CLEANING_INFORMATION": {
        "Missing Values": "Median Imputation",
        "Outliers": "IQR Capping",
        "Duplicates Removed": 3
    },

    "EDA_INFORMATION": {
        "Mean Age": 25,
        "Mean Salary": 35000
    },

    "AI_EXECUTIVE_SUMMARY": (
        "The dataset contains 100 records. "
        "Missing values and outliers were addressed."
    )
}


# Run Email Agent
result = run_email_agent(

    recipient="test@example.com",

    report=sample_report,

    attachment_paths=[]
)


print("\nEMAIL AGENT STATUS:")
print(result.get("status"))

print("\nEMAIL SUBJECT:")
print(result.get("email_subject"))

print("\nAI GENERATED EMAIL:")
print(result.get("email_body"))

print("\nVALIDATED ATTACHMENTS:")
print(result.get("validated_attachments"))

print("\nERROR:")
print(result.get("error"))