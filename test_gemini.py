from services.llm_service import generate_response


# Test prompt
prompt = """
You are an AI Data Science Assistant.

Explain the following:

1. What are missing values?
2. Why should we handle missing values?
3. Explain three techniques to handle missing values.

Give a simple example using Python Pandas.
"""


# Generate Gemini response
print("\nConnecting to Gemini AI...")

try:

    result = generate_response(prompt)

    print("\nGEMINI RESPONSE:\n")

    print(result)

except Exception as e:

    print("\nERROR:")
    print(e)
