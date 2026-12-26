
import pandas as pd

from agents.profiler_agent import run_profiler_agent


# Create a sample dataset
data = {
    "Name": ["John", "David", "Alice", "John", None],
    "Age": [25, 30, 22, 25, 28],
    "Salary": [30000, 45000, 25000, 30000, None],
    "City": ["Hyderabad", "Vijayawada", "Chennai", "Hyderabad", "Delhi"]
}

df = pd.DataFrame(data)


# Execute the Profiler Agent
result = run_profiler_agent(df)


# Display results
print("Agent Status:", result["status"])

if result["status"] == "completed":

    print("\nDataset Overview:")
    print(result["profile"]["overview"])

    print("\nMissing Values:")
    print(result["profile"]["missing"])

    print("\nDuplicate Analysis:")
    print(result["profile"]["duplicates"])

else:
    print("Error:", result["error"])
    
print("\nAI-GENERATED DATASET INSIGHTS:\n")

print(result.get("ai_insights", ""))

print("\nERROR:")

print(result.get("error", ""))