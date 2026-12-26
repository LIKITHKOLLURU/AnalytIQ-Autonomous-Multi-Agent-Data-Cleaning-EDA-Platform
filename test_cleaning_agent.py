import pandas as pd
from agents.cleaning_agent import run_cleaning_agent
# Create sample dataset
data = {
    "Name": ["John", "David", "Alice", "John", None],
    "Age": [25, 30, 22, 25, 28],
    "Salary": [30000, 45000, 25000, 30000, 1000000],
    "City": [
        "Hyderabad",
        "Vijayawada",
        "Chennai",
        "Hyderabad",
        None
    ]
}

df = pd.DataFrame(data)

print("Original Dataset:")
print(df)

# Execute cleaning agent
result = run_cleaning_agent(df)

print("\nAgent Status:", result["status"])

print("\nCleaned Dataset:")
print(result["cleaned_dataframe"])

print("\nCleaning Log:")
print(result["cleaning_log"])

print("\nOutlier Log:")
print(result["outlier_log"])

print("\nAI CLEANING RECOMMENDATIONS:\n")

print(
    result.get(
        "ai_recommendations",
        "No recommendations available."
    )
)
