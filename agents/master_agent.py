
from typing import TypedDict, Any
import pandas as pd

import os

from services.pdf_service import generate_pdf_report

from services.persistence_service import (
    save_dataset_information,
    save_cleaning_history,
    save_eda_report,
    save_email_log
)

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

    dataset_id: str
    database_status: str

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



# -----------------------------------------
# PREPARE ALL EMAIL ATTACHMENTS
# -----------------------------------------

def prepare_email_attachments(state: MasterState):

    """
    Export cleaned dataset, generate PDF,
    and collect visualization images.
    """

    try:

        output_dir = "outputs/email_attachments"

        os.makedirs(output_dir, exist_ok=True)

        cleaned_df = state["cleaned_dataframe"]

        report_result = state["report_result"]

        visualization_result = state["visualization_result"]

        attachment_paths = []

        # 1. Export cleaned dataset as CSV
        csv_path = os.path.join(
            output_dir,
            "cleaned_dataset.csv"
        )

        cleaned_df.to_csv(
            csv_path,
            index=False
        )

        attachment_paths.append(csv_path)

        # 2. Export cleaned dataset as Excel
        excel_path = os.path.join(
            output_dir,
            "cleaned_dataset.xlsx"
        )

        cleaned_df.to_excel(
            excel_path,
            index=False
        )

        attachment_paths.append(excel_path)

        # 3. Generate complete PDF report
        pdf_path = os.path.join(
            output_dir,
            "AutoData_AI_Complete_Report.pdf"
        )

        # Include visualization output for PDF generation
        pdf_input = dict(report_result)

        pdf_input["visualization_result"] = (
            visualization_result
        )

        generate_pdf_report(
            pdf_input,
            pdf_path
        )

        attachment_paths.append(pdf_path)

        # 4. Collect all exported chart images
        chart_paths = visualization_result.get(
            "chart_paths", {}
        )

        for chart_name, chart_path in chart_paths.items():

            if os.path.isfile(chart_path):
                attachment_paths.append(chart_path)

            else:
                raise FileNotFoundError(
                    f"Chart not found: {chart_path}"
                )

        return {
            "attachment_paths": attachment_paths,
            "attachment_status": "completed",
            "error": ""
        }

    except Exception as e:

        return {
            "attachment_paths": [],
            "attachment_status": "failed",
            "error": f"Attachment preparation failed: {str(e)}"
        }


# Step 6: Run Email Agent

# -----------------------------------------
# STEP 6: RUN EMAIL AGENT WITH ATTACHMENTS
# -----------------------------------------

def email_node(state: MasterState):

    try:

        recipient = state.get("recipient", "")

        report = state["report_result"].get(
            "report", {}
        )

        # Prepare CSV, Excel, PDF and chart attachments
        attachment_result = prepare_email_attachments(
            state
        )

        if attachment_result.get("attachment_status") != "completed":

            raise RuntimeError(
                attachment_result.get(
                    "error",
                    "Attachment preparation failed"
                )
            )

        attachments = attachment_result["attachment_paths"]

        print("\nTOTAL EMAIL ATTACHMENTS:")
        print(len(attachments))

        # Execute Email Agent
        result = run_email_agent(
            recipient=recipient,
            report=report,
            attachment_paths=attachments
        )

        # Check actual SMTP delivery status
        if result.get("status") != "sent":

            raise RuntimeError(
                result.get(
                    "error",
                    "SMTP email sending failed"
                )
            )

        return {
            "email_result": result,
            "attachment_paths": attachments,
            "execution_log": state.get(
                "execution_log", []
            ) + ["Email Agent: SMTP delivery successful"]
        }

    except Exception as e:

        return {
            "status": "failed",
            "error": f"Email Agent: {str(e)}",
            "execution_log": state.get(
                "execution_log", []
            ) + ["Email Agent failed"]
        }



# Step 9: Save all results to MongoDB
def database_node(state: MasterState):

    try:

        df = state["dataframe"]

        dataset_name = state.get(
            "dataset_name",
            "uploaded_dataset"
        )

        # Save dataset information
        dataset_id = save_dataset_information(
            df,
            dataset_name
        )

        if not dataset_id:
            raise RuntimeError("Dataset storage failed")

        # Save cleaning history
        cleaning_id = save_cleaning_history(
            dataset_id,
            state["cleaning_result"]
        )

        if not cleaning_id:
            raise RuntimeError("Cleaning history storage failed")

        # Save EDA report
        eda_id = save_eda_report(
            dataset_id,
            state["eda_result"],
            state["report_result"]
        )

        if not eda_id:
            raise RuntimeError("EDA report storage failed")

        # Save email preparation log
        email_result = state["email_result"]

        email_id = save_email_log(
            dataset_id,
            email_result,
            state.get("recipient", "")
        )

        if not email_id:
            raise RuntimeError("Email log storage failed")

        return {

            "dataset_id": dataset_id,

            "database_status": "completed",

            "execution_log": state.get(
                "execution_log", []
            ) + ["MongoDB Persistence completed"]
        }

    except Exception as e:

        return {

            "database_status": "failed",

            "status": "failed",

            "error": f"MongoDB Persistence: {str(e)}"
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
    workflow.add_node(
    "database",
    database_node
    )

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

    workflow.add_conditional_edges(
    "email",
    check_status,
    {
        "continue": "database",
        "failed": END
    }
)

    workflow.add_edge("database", END)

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

        "dataset_name": "master_agent_dataset.csv",

        "database_status": "pending",

        "status": "running",

        "error": ""
    }

    result = graph.invoke(initial_state)

    if result.get("status") != "failed":
        result["status"] = "completed"

    return result
