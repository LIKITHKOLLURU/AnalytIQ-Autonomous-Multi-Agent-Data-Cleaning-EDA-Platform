
import pandas as pd

from agents.visualization_agent import run_visualization_agent


# Sample dataset
data = {
    "Name": ["John", "David", "Alice", "Robert", "Mary", "Peter"],
    "Age": [25, 30, 22, 35, 28, 40],
    "Salary": [30000, 45000, 25000, 55000, 40000, 65000],
    "City": [
        "Hyderabad",
        "Vijayawada",
        "Chennai",
        "Bangalore",
        "Hyderabad",
        "Chennai"
    ],
    "Experience": [2, 5, 1, 8, 4, 10]
}

df = pd.DataFrame(data)


# Execute Visualization Agent
result = run_visualization_agent(df)


print("\nVISUALIZATION AGENT STATUS:")
print(result.get("status"))

print("\nEXPORTED CHART PATHS:")

for name, path in result.get("chart_paths", {}).items():
    print(name, ":", path)

print("\nTOTAL CHARTS EXPORTED:")
print(len(result.get("chart_paths", {})))

print("\nCHART EXPORT ERROR:")
print(result.get("error", "None"))
