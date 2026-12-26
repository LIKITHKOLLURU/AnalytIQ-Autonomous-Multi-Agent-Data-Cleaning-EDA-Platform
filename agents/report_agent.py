import json

from services.llm_service import generate_response
from typing import TypedDict, Any
from langgraph.graph import StateGraph, START, END
from datetime import datetime


# Define the state shared by the Report Agent
class ReportState(TypedDict, total=False):
    profile: Any
    cleaning_result: Any
    eda_result: Any
    visualization_result: Any

    # Intermediate fields
    dataset_information: Any
    cleaning_information: Any
    eda_information: Any
    visualization_information: Any

    ai_summary: str

    # Final output
    report: dict
    status: str
    error: str


# Step 1: Collect dataset information

def collect_dataset_information(state):

    profile = state.get("profile", {})

    # Extract nested profile if the complete
    # Profiler Agent result was passed
    if "profile" in profile:
        profile = profile["profile"]

    return {
        "dataset_information": profile.get(
            "overview", {}
        )
    }


# Step 2: Prepare cleaning information
def prepare_cleaning_information(state):

    cleaning = state.get("cleaning_result", {})

    return {
        "cleaning_information": {
            "cleaning_log": cleaning.get("cleaning_log"),
            "outlier_log": cleaning.get("outlier_log"),
            "duplicate_count": cleaning.get("duplicate_count", 0)
        }
    }


# Step 3: Prepare EDA information
def prepare_eda_information(state):

    eda = state.get("eda_result", {})

    return {
        "eda_information": {
            "statistics": eda.get("statistical_report", {}),
            "column_types": eda.get("column_types", {}),
            "correlations": eda.get("correlation_report", {})
        }
    }


# Step 4: Prepare visualization information
def prepare_visualization_information(state):

    visualization = state.get("visualization_result", {})

    return {
        "visualization_information": {
            "numerical_charts": list(
                visualization.get("numerical_charts", {}).keys()
            ),
            "categorical_charts": list(
                visualization.get("categorical_charts", {}).keys()
            ),
            "scatter_charts": list(
                visualization.get("scatter_charts", {}).keys()
            ),
            "time_series_charts": list(
                visualization.get("time_series_charts", {}).keys()
            )
        }
    }


# Step 5: Generate final structured report
def generate_final_report(state):

    report = {
        "report_title": "AutoData AI - Dataset Analysis Report",

        "generated_at": datetime.now().strftime(
            "%Y-%m-%d %H:%M:%S"
        ),

        "dataset_information": state.get(
            "dataset_information", {}
        ),

        "cleaning_information": state.get(
            "cleaning_information", {}
        ),

        "eda_information": state.get(
            "eda_information", {}
        ),

        "visualization_information": state.get(
            "visualization_information", {}
        )
    }

    return {
        "report": report,
        "status": "completed",
        "error": ""
    }


# Build LangGraph workflow
def build_report_graph():

    workflow = StateGraph(ReportState)

    workflow.add_node(
        "dataset_information",
        collect_dataset_information
    )

    workflow.add_node(
        "cleaning_information",
        prepare_cleaning_information
    )

    workflow.add_node(
        "eda_information",
        prepare_eda_information
    )

    workflow.add_node(
    "ai_report_summary",
    generate_ai_report_summary
    )

    workflow.add_node(
        "visualization_information",
        prepare_visualization_information
    )

    workflow.add_node(
        "generate_report",
        generate_final_report
    )

    workflow.add_edge(START, "dataset_information")
    workflow.add_edge(
        "dataset_information",
        "cleaning_information"
    )

    workflow.add_edge(
        "cleaning_information",
        "eda_information"
    )

    workflow.add_edge(
        "eda_information",
        "visualization_information"
    )

    workflow.add_edge(
        "visualization_information",
        "generate_report"
    )

    workflow.add_edge(
    "generate_report",
    "ai_report_summary"
    )

    workflow.add_edge(
    "ai_report_summary",
    END
    )

    return workflow.compile()


# Main function
def run_report_agent(
    profile,
    cleaning_result,
    eda_result,
    visualization_result
):

    graph = build_report_graph()

    initial_state = {
        "profile": profile,
        "cleaning_result": cleaning_result,
        "eda_result": eda_result,
        "visualization_result": visualization_result
    }

    return graph.invoke(initial_state)



# Generate AI-powered report summary
def generate_ai_report_summary(state):

    try:

        report = state.get("report", {})

        # Convert report into JSON
        report_text = json.dumps(
            report,
            default=str,
            indent=2
        )

        prompt = f"""
        You are an expert Data Science Report Analyst.

        Analyze the following AutoData AI report.

        REPORT INFORMATION:

        {report_text}

        Generate a professional executive summary containing:

        1. Overall dataset assessment.
        2. Important data quality findings.
        3. Summary of cleaning operations.
        4. Important statistical observations.
        5. Important correlation findings.
        6. Visualization summary.
        7. Potential limitations.
        8. Recommendations for improvement.
        9. Final conclusion.

        IMPORTANT:

        - Use only information available in the report.
        - Do not invent statistics or cleaning operations.
        - Do not claim to have inspected chart images.
        - Clearly mention small dataset limitations.
        - Do not confuse recommendations with completed actions.
        - Use professional report language.
        """

        ai_summary = generate_response(prompt)

        # Add AI summary to the original report
        updated_report = report.copy()

        updated_report["AI_Executive_Summary"] = ai_summary

        return {
            "report": updated_report,
            "ai_summary": ai_summary,
            "error": ""
        }

    except Exception as e:

        return {
            "ai_summary": "",
            "error": str(e)
        }

