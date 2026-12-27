import pandas as pd

from agents.master_agent import run_master_agent
from services.pdf_service import generate_pdf_report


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


# Execute complete Master Agent
result = run_master_agent(
    df,
    recipient="test@example.com"
)


if result.get("status") == "completed":

    # Retrieve Report Agent output
    report_result = result.get("report_result", {})

    # Retrieve chart paths
    visualization_result = report_result.get(
        "visualization_result", {}
    )

    chart_paths = visualization_result.get(
        "chart_paths", {}
    )

    print("\nTOTAL CHARTS AVAILABLE:")
    print(len(chart_paths))

    # Generate PDF
    pdf_path = generate_pdf_report(
        report_result,
        "reports/AutoData_AI_Complete_Report.pdf"
    )

    print("\nPDF GENERATED SUCCESSFULLY!")
    print("PDF Location:", pdf_path)

else:

    print("\nMASTER AGENT FAILED!")
    print(result.get("error"))
