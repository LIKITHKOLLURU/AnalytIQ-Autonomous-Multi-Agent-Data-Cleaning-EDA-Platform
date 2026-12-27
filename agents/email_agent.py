
import json
import re
import os

from typing import TypedDict, Any
from langgraph.graph import StateGraph, START, END

from services.llm_service import generate_response
from services.email_service import send_email


# Define Email Agent State
class EmailState(TypedDict, total=False):

    recipient: str
    report: dict
    attachment_paths: list

    email_subject: str
    email_body: str
    validated_attachments: list

    ai_email_content: str
    smtp_result: dict

    status: str
    error: str


# Step 1: Validate recipient
def validate_recipient(state):

    recipient = state.get("recipient", "")

    pattern = r"^[\w\.-]+@[\w\.-]+\.\w+$"

    if not re.match(pattern, recipient):
        return {
            "status": "failed",
            "error": "Invalid recipient email address."
        }

    return {
        "status": "valid",
        "error": ""
    }


# Step 2: Prepare email subject
def prepare_email_subject(state):

    report = state.get("report", {})

    title = report.get(
        "REPORT_TITLE",
        report.get(
            "report_title",
            "AutoData AI Analysis Report"
        )
    )

    return {
        "email_subject": title
    }


# Step 3: Generate email using Gemini
def generate_ai_email(state):

    try:

        report = state.get("report", {})

        report_text = json.dumps(
            report,
            default=str,
            indent=2
        )

        prompt = f"""
        You are a professional email writing assistant
        for an AI-powered data analysis platform.

        Generate a professional email body for sharing
        an AutoData AI analysis report.

        REPORT INFORMATION:
        {report_text}

        Requirements:

        1. Start with a professional greeting.
        2. Explain that the dataset analysis is complete.
        3. Mention important dataset information.
        4. Summarize important cleaning operations.
        5. Mention important EDA findings if available.
        6. Mention that the report is attached.
        7. Keep the email concise and professional.
        8. End with Regards, AutoData AI.

        Important:
        - Use only the supplied report information.
        - Do not invent statistics or results.
        - Do not claim an attachment was sent.
        - Do not claim the email has been delivered.
        - Return only the email body.
        """

        ai_content = generate_response(prompt)

        if not isinstance(ai_content, str):
            raise ValueError(
                "Gemini returned an invalid email response."
            )

        return {
            "email_body": ai_content,
            "ai_email_content": ai_content,
            "error": ""
        }

    except Exception as e:

        return {
            "email_body": "",
            "ai_email_content": "",
            "error": str(e)
        }


# Step 4: Validate attachment paths
def validate_attachments(state):

    attachment_paths = state.get(
        "attachment_paths", []
    )

    valid_files = []
    missing_files = []

    for path in attachment_paths:

        if os.path.isfile(path):
            valid_files.append(path)

        else:
            missing_files.append(path)

    if missing_files:

        return {
            "validated_attachments": valid_files,
            "status": "failed",
            "error": (
                "Some attachments do not exist: "
                + ", ".join(missing_files)
            )
        }

    return {
        "validated_attachments": valid_files,
        "status": "completed",
        "error": ""
    }



# -----------------------------------------
# STEP 6: SEND EMAIL USING SMTP
# -----------------------------------------

def send_email_node(state: EmailState):

    try:

        # Stop if recipient or attachment validation failed
        if state.get("status") == "failed":
            return {
                "smtp_result": {
                    "status": "failed",
                    "error": state.get("error", "Validation failed.")
                },
                "status": "failed"
            }

        recipient = state.get("recipient", "")
        subject = state.get("email_subject", "")
        body = state.get("email_body", "")

        attachments = state.get(
            "validated_attachments", []
        )

        if not body:
            raise ValueError(
                "Email body was not generated."
            )

        # Send email through Gmail SMTP
        result = send_email(
            recipient=recipient,
            subject=subject,
            body=body,
            attachment_paths=attachments
        )

        if result.get("status") != "sent":

            return {
                "smtp_result": result,
                "status": "failed",
                "error": result.get(
                    "error",
                    "SMTP email sending failed."
                )
            }

        return {
            "smtp_result": result,
            "status": "sent",
            "error": ""
        }

    except Exception as e:

        return {
            "smtp_result": {
                "status": "failed",
                "error": str(e)
            },
            "status": "failed",
            "error": str(e)
        }



# Step 5: Build Email Agent workflow
def build_email_graph():

    workflow = StateGraph(EmailState)

    workflow.add_node(
        "validate_recipient",
        validate_recipient
    )

    workflow.add_node(
        "prepare_subject",
        prepare_email_subject
    )

    workflow.add_node(
        "generate_ai_email",
        generate_ai_email
    )

    workflow.add_node(
        "validate_attachments",
        validate_attachments
    )

    workflow.add_node(
    "send_email",
    send_email_node
    )

    workflow.add_edge(
        START,
        "validate_recipient"
    )

    workflow.add_edge(
        "validate_recipient",
        "prepare_subject"
    )

    workflow.add_edge(
        "prepare_subject",
        "generate_ai_email"
    )

    workflow.add_edge(
        "generate_ai_email",
        "validate_attachments"
    )

    workflow.add_edge(
    "validate_attachments",
    "send_email"
    )

    workflow.add_edge(
    "send_email",
    END
    )

    return workflow.compile()



# -----------------------------------------
# MAIN EMAIL AGENT FUNCTION
# -----------------------------------------

def run_email_agent(
    recipient,
    report,
    attachment_paths=None
):

    graph = build_email_graph()

    initial_state = {

        "recipient": recipient,

        "report": report,

        "attachment_paths": (
            attachment_paths or []
        ),

        "email_subject": "",

        "email_body": "",

        "validated_attachments": [],

        "smtp_result": {},

        "status": "pending",

        "error": ""
    }

    result = graph.invoke(initial_state)

    return result
