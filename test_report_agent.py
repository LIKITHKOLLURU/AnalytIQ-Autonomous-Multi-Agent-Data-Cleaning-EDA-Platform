
import pandas as pd

from agents.report_agent import run_report_agent

# Sample profiler output
profile = {
    "overview": {
        "Total Rows": 100,
        "Total Columns": 5,
        "Missing Values": 10
    }
}

# Sample cleaning output
cleaning_result = {
    "cleaning_log": pd.DataFrame([
        {"Column": "Age", "Action": "Median Imputation"}
    ]),
    "outlier_log": pd.DataFrame([
        {"Column": "Salary", "Treatment": "IQR Capping"}
    ]),
    "duplicate_count": 3
}

# Sample EDA output
eda_result = {
    "statistical_report": {
        "mean": {"Age": 25, "Salary": 35000}
    },
    "column_types": {
        "numerical": ["Age", "Salary"],
        "categorical": ["City"]
    },
    "correlation_report": {
        "strong_correlations": []
    }
}

# Sample visualization output
visualization_result = {
    "numerical_charts": {
        "Age": {},
        "Salary": {}
    },
    "categorical_charts": {
        "City": {}
    },
    "scatter_charts": {
        "Age vs Salary": {}
    },
    "time_series_charts": {}
}

# Run Report Agent
result = run_report_agent(
    profile,
    cleaning_result,
    eda_result,
    visualization_result
)

print("\nAgent Status:", result["status"])

print("\nFINAL REPORT:")

for section, information in result["report"].items():

    print(f"\n{section.upper()}")

    print(information)


print("\nAI-GENERATED EXECUTIVE SUMMARY:\n")

print(
    result.get(
        "ai_summary",
        "No AI summary available."
    )
)

print("\nERROR:")

print(result.get("error", ""))
