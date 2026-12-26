
from typing import TypedDict, Any
import pandas as pd

from langgraph.graph import StateGraph, START, END

# Import all six agents
from agents.profiler_agent import run_profiler_agent
from agents.cleaning_agent import run_cleaning_agent
from agents.eda_agent import run_eda_agent
from agents.visualization_agent import run_visualization_agent
from agents.report_agent import run_report_agent
from agents.email_agent import run_email_agent


# Master Agent Shared State
class MasterState(TypedDict, total=False):

    # Input
    dataframe: Any
    recipient: str
    attachment_paths: list

    # Agent outputs
    profile: dict
    cleaning_result: dict
    cleaned_dataframe: Any
    eda_result: dict
    visualization_result: dict
    report_result: dict
    email_result: dict

    # Workflow tracking
    execution_log: list
    current_agent: str
    status: str
    error: str


# Step 1: Run Profiler Agent
def profiler_node(state: MasterState):

    try:

        df = state["dataframe"]

        result = run_profiler_agent(df)

        if result.get("status") == "failed":
            raise RuntimeError(result.get("error", "Profiling failed"))

        return {
            "profile": result,
            "execution_log": state.get("execution_log", [])
            + ["Profiler Agent completed"]
        }

    except Exception as e:

        return {
            "status": "failed",
            "error": f"Profiler Agent: {str(e)}"
        }


# Step 2: Run Cleaning Agent
def cleaning_node(state: MasterState):

    try:

        df = state["dataframe"]

        result = run_cleaning_agent(df)

        if result.get("status") != "completed":
            raise RuntimeError(result.get("error", "Cleaning failed"))

        cleaned_df = result["cleaned_dataframe"]

        return {
            "cleaning_result": result,
            "cleaned_dataframe": cleaned_df,
            "execution_log": state.get("execution_log", [])
            + ["Cleaning Agent completed"]
        }

    except Exception as e:

        return {
            "status": "failed",
            "error": f"Cleaning Agent: {str(e)}"
        }


# Step 3: Run EDA Agent
def eda_node(state: MasterState):

    try:

        df = state["cleaned_dataframe"]

        result = run_eda_agent(df)

        return {
            "eda_result": result,
            "execution_log": state.get("execution_log", [])
            + ["EDA Agent completed"]
        }

    except Exception as e:

        return {
            "status": "failed",
            "error": f"EDA Agent: {str(e)}"
        }


# Step 4: Run Visualization Agent
def visualization_node(state: MasterState):

    try:

        df = state["cleaned_dataframe"]

        result = run_visualization_agent(df)

        return {
            "visualization_result": result,
            "execution_log": state.get("execution_log", [])
            + ["Visualization Agent completed"]
        }

    except Exception as e:

        return {
            "status": "failed",
            "error": f"Visualization Agent: {str(e)}"
        }


# Step 5: Run Report Agent
def report_node(state: MasterState):

    try:

        result = run_report_agent(

            profile=state["profile"],

            cleaning_result=state["cleaning_result"],

            eda_result=state["eda_result"],

            visualization_result=state["visualization_result"]
        )

        if result.get("status") == "failed":
            raise RuntimeError(result.get("error", "Report generation failed"))

        return {
            "report_result": result,
            "execution_log": state.get("execution_log", [])
            + ["Report Agent completed"]
        }

    except Exception as e:

        return {
            "status": "failed",
            "error": f"Report Agent: {str(e)}"
        }


# Step 6: Run Email Agent
def email_node(state: MasterState):

    try:

        recipient = state.get("recipient", "")

        report = state["report_result"].get("report", {})

        attachments = state.get("attachment_paths", [])

        result = run_email_agent(

            recipient=recipient,

            report=report,

            attachment_paths=attachments
        )

        if result.get("status") != "completed":
            raise RuntimeError(result.get("error", "Email preparation failed"))

        return {
            "email_result": result,
            "execution_log": state.get("execution_log", [])
            + ["Email Agent completed"]
        }

    except Exception as e:

        return {
            "status": "failed",
            "error": f"Email Agent: {str(e)}"
        }


# Step 7: Conditional routing
def check_status(state: MasterState):

    if state.get("status") == "failed":
        return "failed"

    return "continue"


# Step 8: Build Master Graph
def build_master_graph():

    workflow = StateGraph(MasterState)

    workflow.add_node("profiler", profiler_node)
    workflow.add_node("cleaning", cleaning_node)
    workflow.add_node("eda", eda_node)
    workflow.add_node("visualization", visualization_node)
    workflow.add_node("report", report_node)
    workflow.add_node("email", email_node)

    workflow.add_edge(START, "profiler")

    workflow.add_conditional_edges(
        "profiler",
        check_status,
        {
            "continue": "cleaning",
            "failed": END
        }
    )

    workflow.add_conditional_edges(
        "cleaning",
        check_status,
        {
            "continue": "eda",
            "failed": END
        }
    )

    workflow.add_conditional_edges(
        "eda",
        check_status,
        {
            "continue": "visualization",
            "failed": END
        }
    )

    workflow.add_conditional_edges(
        "visualization",
        check_status,
        {
            "continue": "report",
            "failed": END
        }
    )

    workflow.add_conditional_edges(
        "report",
        check_status,
        {
            "continue": "email",
            "failed": END
        }
    )

    workflow.add_edge("email", END)

    return workflow.compile()


# Main function
def run_master_agent(
    df,
    recipient="",
    attachment_paths=None
):

    graph = build_master_graph()

    initial_state = {

        "dataframe": df.copy(),

        "recipient": recipient,

        "attachment_paths": attachment_paths or [],

        "execution_log": [],

        "status": "running",

        "error": ""
    }

    result = graph.invoke(initial_state)

    if result.get("status") != "failed":
        result["status"] = "completed"

    return result
