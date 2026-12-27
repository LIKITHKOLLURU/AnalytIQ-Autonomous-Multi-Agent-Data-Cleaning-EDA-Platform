
from agents.master_agent import run_master_agent
from services.pdf_service import generate_pdf_report

import pandas as pd


# Sample dataset
data = {
    "Name": ["John", "David", "Alice", "John", "Robert", "Mary"],
    "Age": [25, 30, 22, None, 35, 28],
    "Salary": [30000, 45000, 25000, 700000, 55000, 40000],
    "City": [
        "Hyderabad",
        "Vijayawada",
        "Chennai",
        "Hyderabad",
        "Bangalore",
        None
    ],
    "Experience": [2, 5, 1, 3, 8, 4]
}

df = pd.DataFrame(data)


# Run the complete Master Agent
result = run_master_agent(
    df,
    recipient="test@example.com"
)


# Generate PDF
if result.get("status") == "completed":

    report_result = result.get("report_result", {})

    pdf_path = generate_pdf_report(
        report_result,
        "reports/AutoData_AI_Analysis_Report.pdf"
    )

    print("\nPDF GENERATED SUCCESSFULLY!")
    print("PDF Location:", pdf_path)

else:

    print("Master Agent failed:")
    print(result.get("error"))
