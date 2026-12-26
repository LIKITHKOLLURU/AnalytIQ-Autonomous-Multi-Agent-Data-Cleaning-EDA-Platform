
import pandas as pd

from agents.master_agent import run_master_agent


# Sample dataset
data = {

    "Name": [
        "John", "David", "Alice",
        "John", "Robert", "Mary"
    ],

    "Age": [
        25, 30, 22, None, 35, 28
    ],

    "Salary": [
        30000, 45000, 25000,
        700000, 55000, 40000
    ],

    "City": [
        "Hyderabad", "Vijayawada",
        "Chennai", "Hyderabad",
        "Bangalore", None
    ],

    "Experience": [
        2, 5, 1, 3, 8, 4
    ]
}


# Create DataFrame
df = pd.DataFrame(data)


print("\nORIGINAL DATASET:")
print(df)


# Run Master Agent
result = run_master_agent(

    df=df,

    recipient="test@example.com",

    attachment_paths=[]
)


# Display results
print("\nMASTER AGENT STATUS:")
print(result.get("status"))

print("\nEXECUTION LOG:")
print(result.get("execution_log"))

print("\nERROR:")
print(result.get("error"))


if result.get("status") == "completed":

    print("\nCLEANED DATASET:")
    print(result["cleaned_dataframe"])

    print("\nGENERATED REPORT:")
    print(result["report_result"]["report"])

    print("\nAI GENERATED EMAIL:")
    print(
        result["email_result"].get("email_body")
    )
