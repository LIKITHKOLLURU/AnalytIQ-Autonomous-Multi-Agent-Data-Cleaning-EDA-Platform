
from typing import TypedDict, Any

from langgraph.graph import StateGraph, START, END

# Import the profiling function developed in Phase 1
from tools.data_profiling import generate_dataset_profile
from services.llm_service import generate_response
import json


# -----------------------------------------
# 1. DEFINE THE AGENT STATE
# -----------------------------------------

class ProfilerState(TypedDict, total=False):

    dataframe: Any
    profile: dict
    ai_insights: str
    status: str
    error: str


# -----------------------------------------
# 2. CREATE PROFILER AGENT NODE
# -----------------------------------------

def profile_dataset(state: ProfilerState):

    try:
        # Receive the dataset
        df = state["dataframe"]

        # Generate the dataset profile
        profile = generate_dataset_profile(df)

        # Return profiling results
        return {
            "profile": profile,
            "status": "completed",
            "error": ""
        }

    except Exception as e:

        return {
            "status": "failed",
            "error": str(e)
        }

# Generate AI insights from dataset profile
def generate_ai_insights(state):

    try:

        profile = state["profile"]

        # Convert profile into readable JSON
        profile_text = json.dumps(
            profile,
            default=str,
            indent=2
        )

        prompt = f"""
        You are an expert Data Scientist.

        Analyze the following dataset profile.

        DATASET PROFILE:
        {profile_text}

        Provide:

        1. Overall dataset quality.
        2. Important missing-value observations.
        3. Duplicate-value observations.
        4. Numerical and categorical column observations.
        5. Potential data-quality problems.
        6. Recommendations for preprocessing.
        7. Final dataset assessment.

        Do not invent statistics that are not present
        in the supplied dataset profile.

        Present the response using clear headings
        and simple language.
        """

        insights = generate_response(prompt)

        return {
            "ai_insights": insights,
            "status": "completed",
            "error": ""
        }

    except Exception as e:

        return {
            "ai_insights": "",
            "status": "failed",
            "error": str(e)
        }



# -----------------------------------------
# 3. BUILD LANGGRAPH WORKFLOW
# -----------------------------------------

def build_profiler_graph():

    graph = StateGraph(ProfilerState)

    graph.add_node(
        "profile_dataset",
        profile_dataset
    )

    graph.add_node(
        "generate_ai_insights",
        generate_ai_insights
    )

    graph.add_edge(
        START,
        "profile_dataset"
    )

    graph.add_edge(
        "profile_dataset",
        "generate_ai_insights"
    )

    graph.add_edge(
        "generate_ai_insights",
        END
    )

    return graph.compile()


# -----------------------------------------
# 4. EXECUTE PROFILER AGENT
# -----------------------------------------

def run_profiler_agent(df):

    profiler = build_profiler_graph()

    initial_state = {
        "dataframe": df
    }

    result = profiler.invoke(initial_state)

    return result
