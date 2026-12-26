
import pandas as pd

from agents.visualization_agent import run_visualization_agent


# -----------------------------------------
# CREATE SAMPLE DATASET
# -----------------------------------------

data = {
    "Age": [22, 25, 28, 30, 35, 40],
    "Salary": [20000, 30000, 35000, 45000, 50000, 60000],
    "Experience": [1, 2, 3, 5, 7, 10],

    "Department": [
        "IT", "HR", "IT",
        "Finance", "HR", "IT"
    ],

    "City": [
        "Hyderabad", "Chennai", "Hyderabad",
        "Delhi", "Chennai", "Delhi"
    ]
}

df = pd.DataFrame(data)


# -----------------------------------------
# EXECUTE VISUALIZATION AGENT
# -----------------------------------------

result = run_visualization_agent(df)


print("\nAgent Status:")
print(result["status"])


print("\nCOLUMN TYPES:")
print(result["column_types"])


print("\nNUMERICAL CHARTS:")

for column, charts in result["numerical_charts"].items():

    print(f"\nColumn: {column}")

    for chart_name, figure in charts.items():

        print(
            f"{chart_name}: "
            f"{type(figure).__name__}"
        )


print("\nCATEGORICAL CHARTS:")

for column, charts in result["categorical_charts"].items():

    print(f"\nColumn: {column}")

    for chart_name, figure in charts.items():

        print(
            f"{chart_name}: "
            f"{type(figure).__name__}"
        )


print("\nSCATTER CHARTS:")

for name, figure in result["scatter_charts"].items():

    print(name, type(figure).__name__)


print("\nTIME SERIES CHARTS:")

print(result["time_series_charts"])


print("\nCORRELATION CHART:")

print(type(result["correlation_chart"]).__name__)

print("\nAI-GENERATED VISUALIZATION INSIGHTS:\n")

print(
    result.get(
        "ai_insights",
        "No AI insights available."
    )
)

print("\nERROR:")

print(result.get("error", ""))