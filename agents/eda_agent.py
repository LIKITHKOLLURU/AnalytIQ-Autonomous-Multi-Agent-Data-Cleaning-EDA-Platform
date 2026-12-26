import json

from services.llm_service import generate_response

import pandas as pd

from typing import TypedDict, Any

from langgraph.graph import StateGraph, START, END

# Import Phase 1 analysis functions
from tools.statistical_analysis import (
    generate_statistical_report
)

from tools.univariate_bivariate import (
    get_column_types,
    numerical_univariate_analysis,
    categorical_univariate_analysis,
    numerical_bivariate_analysis,
    categorical_numerical_analysis,
    categorical_bivariate_analysis
)

from tools.correlation_analysis import (
    generate_correlation_report
)


# -----------------------------------------
# 1. DEFINE EDA AGENT STATE
# -----------------------------------------

class EDAState(TypedDict, total=False):

    dataframe: Any

    statistical_report: Any

    column_types: Any

    univariate_results: Any

    bivariate_results: Any

    correlation_report: Any

    ai_insights: str

    status: str

    error: str


# -----------------------------------------
# 2. STATISTICAL ANALYSIS NODE
# -----------------------------------------

def statistical_analysis_node(state: EDAState):

    df = state["dataframe"].copy()

    report = generate_statistical_report(df)

    return {
        "statistical_report": report
    }


# -----------------------------------------
# 3. IDENTIFY COLUMN TYPES
# -----------------------------------------


def identify_column_types_node(state: EDAState):

    df = state["dataframe"].copy()

    numerical, categorical = get_column_types(df)

    return {
        "column_types": {
            "numerical": numerical,
            "categorical": categorical
        }
    }



# -----------------------------------------
# 4. UNIVARIATE ANALYSIS NODE
# -----------------------------------------

def univariate_analysis_node(state: EDAState):

    df = state["dataframe"].copy()

    column_types = state["column_types"]

    results = {}

    # Numerical column analysis
    for column in column_types["numerical"]:

        results[column] = numerical_univariate_analysis(
            df,
            column
        )

    # Categorical column analysis
    for column in column_types["categorical"]:

        results[column] = categorical_univariate_analysis(
            df,
            column
        )

    return {
        "univariate_results": results
    }


# -----------------------------------------
# 5. BIVARIATE ANALYSIS NODE
# -----------------------------------------

def bivariate_analysis_node(state: EDAState):

    df = state["dataframe"].copy()

    column_types = state["column_types"]

    numerical_columns = column_types["numerical"]

    categorical_columns = column_types["categorical"]

    results = {}

    # Numerical vs Numerical
    if len(numerical_columns) >= 2:

        for i in range(len(numerical_columns)):

            for j in range(i + 1, len(numerical_columns)):

                col1 = numerical_columns[i]

                col2 = numerical_columns[j]

                results[f"{col1} vs {col2}"] = (
                    numerical_bivariate_analysis(
                        df,
                        col1,
                        col2
                    )
                )

    # Categorical vs Numerical
    for cat_col in categorical_columns:

        for num_col in numerical_columns:

            results[f"{cat_col} vs {num_col}"] = (
                categorical_numerical_analysis(
                    df,
                    cat_col,
                    num_col
                )
            )

    # Categorical vs Categorical
    if len(categorical_columns) >= 2:

        for i in range(len(categorical_columns)):

            for j in range(i + 1, len(categorical_columns)):

                col1 = categorical_columns[i]

                col2 = categorical_columns[j]

                results[f"{col1} vs {col2}"] = (
                    categorical_bivariate_analysis(
                        df,
                        col1,
                        col2
                    )
                )

    return {
        "bivariate_results": results
    }


# -----------------------------------------
# 6. CORRELATION ANALYSIS NODE
# -----------------------------------------

def correlation_analysis_node(state: EDAState):

    df = state["dataframe"].copy()

    report = generate_correlation_report(df)

    return {
        "correlation_report": report
    }


# -----------------------------------------
# 7. BUILD EDA WORKFLOW
# -----------------------------------------

def build_eda_graph():

    workflow = StateGraph(EDAState)

    workflow.add_node(
        "statistical_analysis",
        statistical_analysis_node
    )

    workflow.add_node(
        "identify_columns",
        identify_column_types_node
    )

    workflow.add_node(
        "univariate_analysis",
        univariate_analysis_node
    )

    workflow.add_node(
        "bivariate_analysis",
        bivariate_analysis_node
    )

    workflow.add_node(
        "correlation_analysis",
        correlation_analysis_node
    )

    workflow.add_node(
    "ai_insights",
    generate_eda_insights
    )

    workflow.add_edge(
        START,
        "statistical_analysis"
    )

    workflow.add_edge(
        "statistical_analysis",
        "identify_columns"
    )

    workflow.add_edge(
        "identify_columns",
        "univariate_analysis"
    )

    workflow.add_edge(
        "univariate_analysis",
        "bivariate_analysis"
    )

    workflow.add_edge(
        "bivariate_analysis",
        "correlation_analysis"
    )

    workflow.add_edge(
    "correlation_analysis",
    "ai_insights"
    )

    workflow.add_edge(
    "ai_insights",
    END
    )

    return workflow.compile()


# -----------------------------------------
# 8. EXECUTE EDA AGENT
# -----------------------------------------

def run_eda_agent(df):

    eda_graph = build_eda_graph()

    initial_state = {
        "dataframe": df.copy()
    }

    result = eda_graph.invoke(initial_state)

    result["status"] = "completed"

    return result


# Generate AI-powered EDA insights
def generate_eda_insights(state):

    try:

        # Collect EDA results
        statistical_report = state.get(
            "statistical_report", {}
        )

        column_types = state.get(
            "column_types", {}
        )

        correlation_report = state.get(
            "correlation_report", {}
        )

        # Prepare information for Gemini
        eda_information = {

            "Statistical Analysis": statistical_report,

            "Column Types": column_types,

            "Correlation Analysis": correlation_report
        }

        # Convert results into JSON
        eda_text = json.dumps(
            eda_information,
            default=str,
            indent=2
        )

        prompt = f"""
        You are an expert Data Scientist.

        Analyze the following Exploratory Data Analysis results.

        EDA RESULTS:

        {eda_text}

        Provide the following insights:

        1. Overall dataset observations.
        2. Numerical feature analysis.
        3. Categorical feature analysis.
        4. Mean, median and standard deviation interpretation.
        5. Distribution and skewness observations.
        6. Strong positive and negative correlations.
        7. Potential relationships between features.
        8. Important findings.
        9. Recommendations for further analysis.

        IMPORTANT:

        - Use only the supplied statistical results.
        - Do not invent numerical values.
        - Explain correlations without claiming causation.
        - Mention limitations if the dataset is very small.
        - Use simple and understandable language.

        Present the response with headings and bullet points.
        """

        insights = generate_response(prompt)

        return {
            "ai_insights": insights,
            "error": ""
        }

    except Exception as e:

        return {
            "ai_insights": "",
            "error": str(e)
        }

