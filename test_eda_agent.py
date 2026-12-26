
import pandas as pd

from agents.eda_agent import run_eda_agent



# Create sample dataset
data = {
    "Age": [22, 25, 28, 30, 35, 40],
    "Salary": [20000, 30000, 35000, 45000, 50000, 60000],
    "Experience": [1, 2, 3, 5, 7, 10],
    "Department": [
        "IT",
        "HR",
        "IT",
        "Finance",
        "HR",
        "IT"
    ],
    "City": [
        "Hyderabad",
        "Chennai",
        "Hyderabad",
        "Delhi",
        "Chennai",
        "Delhi"
    ]
}

df = pd.DataFrame(data)


# Execute EDA Agent
result = run_eda_agent(df)
from tools.univariate_bivariate import get_column_types

column_types = get_column_types(df)

print("\nColumn Types:", column_types)
print("Return Type:", type(column_types))

print("\nAgent Status:")
print(result["status"])


print("\nSTATISTICAL ANALYSIS")
print(result["statistical_report"])


print("\nCOLUMN TYPES")
print(result["column_types"])


print("\nUNIVARIATE ANALYSIS")

for column, analysis in result["univariate_results"].items():

    print(f"\nColumn: {column}")
    print(analysis)


print("\nBIVARIATE ANALYSIS")

for pair, analysis in result["bivariate_results"].items():

    print(f"\n{pair}")
    print(analysis)


print("\nCORRELATION ANALYSIS")
print(result["correlation_report"])

print("\nAI-GENERATED EDA INSIGHTS:\n")

print(
    result.get(
        "ai_insights",
        "No AI insights available."
    )
)

print("\nERROR:")

print(result.get("error", ""))
