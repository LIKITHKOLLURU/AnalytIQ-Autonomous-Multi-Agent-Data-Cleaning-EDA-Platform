
from agents.email_agent import run_email_agent


# Sample report
report = {

    "report_title": "AutoData AI Analysis Report",

    "dataset_information": {

        "Total Rows": 100,

        "Total Columns": 5,

        "Total Missing Values": 3

    },

    "cleaning_information": {

        "duplicate_count": 0

    }

}


# Recipient email
recipient = "your_test_recipient@gmail.com"


# Execute Email Agent
result = run_email_agent(

    recipient=recipient,

    report=report,

    attachment_paths=[]

)


# Display results
print("\nEMAIL AGENT STATUS:")
print(result.get("status"))

print("\nEMAIL SUBJECT:")
print(result.get("email_subject"))

print("\nSMTP RESULT:")
print(result.get("smtp_result"))

print("\nERROR:")
print(result.get("error", "None"))
