
import os

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI


# Load environment variables from .env
load_dotenv()


# Initialize Gemini model
def get_llm():

    api_key = os.getenv("GOOGLE_API_KEY")

    model_name = os.getenv(
        "GEMINI_MODEL",
        "gemini-3.6-flash"
    )

    if not api_key:
        raise ValueError(
            "GOOGLE_API_KEY is missing. "
            "Please configure it in your .env file."
        )

    llm = ChatGoogleGenerativeAI(
        model=model_name,
        google_api_key=api_key,
        max_retries=2
    )

    return llm


# Generate AI response
def generate_response(prompt):

    try:

        llm = get_llm()

        response = llm.invoke(prompt)

        if isinstance(response.content, str):
            return response.content

        return "\n".join(
            block.get("text", "")
            for block in response.content
            if isinstance(block, dict) and block.get("type") == "text"
        )

    except Exception as e:

        raise RuntimeError(
            f"Gemini API Error: {str(e)}"
        )
