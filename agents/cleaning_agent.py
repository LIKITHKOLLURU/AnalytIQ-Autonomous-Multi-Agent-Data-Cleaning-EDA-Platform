import json

from services.llm_service import generate_response
import pandas as pd

from typing import TypedDict, Any

from langgraph.graph import StateGraph, START, END

# Import existing cleaning functions
from tools.data_cleaning import (
    detect_missing_values,
    handle_missing_values,
    detect_duplicates,
    remove_duplicates,
    detect_outliers_iqr,
    cap_outliers_iqr
)


# -----------------------------------------
# 1. DEFINE CLEANING AGENT STATE
# -----------------------------------------

class CleaningState(TypedDict, total=False):

    dataframe: Any
    missing_report: Any
    duplicate_report: Any
    cleaning_log: Any

    cleaned_dataframe: Any
    outlier_log: Any
    duplicate_count: int
    ai_recommendations: str

    status: str
    error: str


# -----------------------------------------
# 2. DETECT DATA QUALITY ISSUES
# -----------------------------------------

def inspect_dataset(state: CleaningState):

    df = state["dataframe"].copy()

    missing_report = detect_missing_values(df)

    duplicate_report = detect_duplicates(df)

    return {
        "dataframe": df,
        "missing_report": missing_report,
        "duplicate_report": duplicate_report
    }


# -----------------------------------------
# 3. CLEAN MISSING VALUES
# -----------------------------------------

def clean_missing_values(state: CleaningState):

    df = state["dataframe"].copy()

    strategies = {}

    missing_report = state["missing_report"]

    if not missing_report.empty:

        for column in missing_report["Column"]:

            if pd.api.types.is_numeric_dtype(df[column]):

                strategies[column] = "Median"

            else:

                strategies[column] = "Mode"

        df, log = handle_missing_values(df, strategies)

    else:

        log = pd.DataFrame()

    return {
        "dataframe": df,
        "cleaning_log": log
    }


# -----------------------------------------
# 4. REMOVE DUPLICATE RECORDS
# -----------------------------------------

def clean_duplicates(state: CleaningState):

    df = state["dataframe"].copy()

    duplicate_count = int(df.duplicated().sum())

    if duplicate_count > 0:

        # Remove duplicate records, keeping first occurrence
        df = df.drop_duplicates(
        keep="first"
    ).reset_index(drop=True)


    return {
        "dataframe": df,
        "duplicate_count": duplicate_count
    }


# -----------------------------------------
# 5. TREAT NUMERICAL OUTLIERS
# -----------------------------------------


def clean_outliers(state: CleaningState):

    df = state["dataframe"].copy()

    numerical_columns = df.select_dtypes(
        include="number"
    ).columns

    outlier_log = []

    for column in numerical_columns:

        # Calculate Q1 and Q3
        q1 = df[column].quantile(0.25)
        q3 = df[column].quantile(0.75)

        # Calculate IQR
        iqr = q3 - q1

        # Calculate lower and upper limits
        lower_limit = q1 - (1.5 * iqr)
        upper_limit = q3 + (1.5 * iqr)

        # Detect outliers
        outlier_mask = (
            (df[column] < lower_limit) |
            (df[column] > upper_limit)
        )

        outlier_count = int(outlier_mask.sum())

        # Apply IQR capping when outliers exist
        if outlier_count > 0:

            df[column] = df[column].clip(
                lower=lower_limit,
                upper=upper_limit
            )

            outlier_log.append({
                "Column": column,
                "Outliers Detected": outlier_count,
                "Treatment": "IQR Capping",
                "Lower Limit": lower_limit,
                "Upper Limit": upper_limit
            })

    return {
    "dataframe": df,
    "outlier_log": pd.DataFrame(outlier_log)
}



# -----------------------------------------
# 6. BUILD CLEANING WORKFLOW
# -----------------------------------------


def build_cleaning_graph():

    workflow = StateGraph(CleaningState)

    # Register all nodes
    workflow.add_node("inspect", inspect_dataset)

    workflow.add_node(
        "ai_recommendations",
        generate_cleaning_recommendations
    )

    workflow.add_node(
        "missing_values",
        clean_missing_values
    )

    workflow.add_node(
        "duplicates",
        clean_duplicates
    )

    workflow.add_node(
        "outliers",
        clean_outliers
    )

    # Define workflow execution order
    workflow.add_edge(START, "inspect")

    workflow.add_edge(
        "inspect",
        "ai_recommendations"
    )

    workflow.add_edge(
        "ai_recommendations",
        "missing_values"
    )

    workflow.add_edge(
        "missing_values",
        "duplicates"
    )

    workflow.add_edge(
        "duplicates",
        "outliers"
    )

    workflow.add_edge("outliers", END)

    return workflow.compile()



# -----------------------------------------
# 7. EXECUTE CLEANING AGENT
# -----------------------------------------


def run_cleaning_agent(df):

    cleaning_graph = build_cleaning_graph()

    initial_state = {
        "dataframe": df.copy(),
        "cleaning_log": pd.DataFrame(),
        "outlier_log": pd.DataFrame(),
        "duplicate_count": 0
    }

    result = cleaning_graph.invoke(initial_state)

    result["cleaned_dataframe"] = result["dataframe"]

    result["status"] = "completed"

    return result


# Generate AI-based cleaning recommendations
def generate_cleaning_recommendations(state):

    try:

        df = state["dataframe"]

        # Collect dataset quality information
        missing_values = (
            df.isnull().sum().to_dict()
        )

        duplicate_count = int(
            df.duplicated().sum()
        )

        numerical_columns = (
            df.select_dtypes(include="number").columns.tolist()
        )

        categorical_columns = (
            df.select_dtypes(
                include=["object", "category", "string"]
            ).columns.tolist()
        )

        dataset_information = {

            "Rows": len(df),

            "Columns": len(df.columns),

            "Missing Values": missing_values,

            "Duplicate Rows": duplicate_count,

            "Numerical Columns": numerical_columns,

            "Categorical Columns": categorical_columns
        }

        prompt = f"""
        You are an expert Data Cleaning Assistant.

        Analyze this dataset information:

        {json.dumps(dataset_information, default=str, indent=2)}

        Recommend suitable cleaning strategies.

        Consider:

        1. Missing value handling.
        2. Numerical imputation.
        3. Categorical imputation.
        4. Duplicate handling.
        5. Outlier handling.

        IMPORTANT:
        - Do not invent dataset information.
        - Consider the dataset size.
        - Do not recommend blindly deleting valuable data.
        - Explain why each strategy is suitable.
        - Return recommendations as clear bullet points.
        """

        recommendations = generate_response(prompt)

        return {
            "ai_recommendations": recommendations
        }

    except Exception as e:

        return {
            "ai_recommendations": "",
            "error": str(e)
        }
