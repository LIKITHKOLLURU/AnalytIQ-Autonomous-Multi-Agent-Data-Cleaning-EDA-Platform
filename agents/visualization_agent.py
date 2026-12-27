import json
from services.llm_service import generate_response
import pandas as pd
import os
import re
import plotly.graph_objects as go
from tools.visualization import export_chart_as_image
from typing import TypedDict, Any
from langgraph.graph import StateGraph, START, END

# Import existing visualization functions
from tools.visualization import (
    get_visualization_columns,
    create_numerical_charts,
    create_categorical_charts,
    create_scatter_plot,
    create_time_series_chart,
    create_correlation_heatmap
)


# -----------------------------------------
# 1. DEFINE VISUALIZATION AGENT STATE
# -----------------------------------------

class VisualizationState(TypedDict, total=False):

    dataframe: Any

    column_types: Any

    numerical_charts: Any

    categorical_charts: Any

    scatter_charts: Any

    ai_insights: str

    time_series_charts: Any

    correlation_chart: Any

    chart_paths: dict

    status: str

    error: str


# -----------------------------------------
# 2. IDENTIFY COLUMN TYPES
# -----------------------------------------

def identify_visualization_columns(state):
    df = state["dataframe"].copy()

    numerical, categorical, datetime = get_visualization_columns(df)

    column_types = {
        "numerical": numerical,
        "categorical": categorical,
        "datetime": datetime
    }

    return {"column_types": column_types}

# -----------------------------------------
# 3. GENERATE NUMERICAL CHARTS
# -----------------------------------------

def generate_numerical_visualizations(state: VisualizationState):

    df = state["dataframe"].copy()

    column_types = state["column_types"]

    results = {}

    for column in column_types["numerical"]:

        charts = create_numerical_charts(
            df,
            column
        )

        results[column] = charts

    return {
        "numerical_charts": results
    }


# -----------------------------------------
# 4. GENERATE CATEGORICAL CHARTS
# -----------------------------------------

def generate_categorical_visualizations(state: VisualizationState):

    df = state["dataframe"].copy()

    column_types = state["column_types"]

    results = {}

    for column in column_types["categorical"]:

        charts = create_categorical_charts(
            df,
            column
        )

        results[column] = charts

    return {
        "categorical_charts": results
    }


# -----------------------------------------
# 5. GENERATE SCATTER PLOTS
# -----------------------------------------

def generate_scatter_visualizations(state: VisualizationState):

    df = state["dataframe"].copy()

    numerical_columns = state["column_types"]["numerical"]

    results = {}

    # Limit pairs to avoid excessive chart generation
    for i in range(len(numerical_columns)):

        for j in range(i + 1, len(numerical_columns)):

            x_column = numerical_columns[i]

            y_column = numerical_columns[j]

            chart = create_scatter_plot(
                df,
                x_column,
                y_column
            )

            results[f"{x_column} vs {y_column}"] = chart

    return {
        "scatter_charts": results
    }


# -----------------------------------------
# 6. GENERATE TIME SERIES CHARTS
# -----------------------------------------

def generate_time_series_visualizations(state: VisualizationState):

    df = state["dataframe"].copy()

    column_types = state["column_types"]

    date_columns = column_types["datetime"]

    numerical_columns = column_types["numerical"]

    results = {}

    for date_column in date_columns:

        for numerical_column in numerical_columns:

            chart = create_time_series_chart(
                df,
                date_column,
                numerical_column
            )

            results[f"{date_column} vs {numerical_column}"] = chart

    return {
        "time_series_charts": results
    }


# -----------------------------------------
# 7. GENERATE CORRELATION HEATMAP
# -----------------------------------------

def generate_correlation_visualization(state: VisualizationState):

    df = state["dataframe"].copy()

    chart = create_correlation_heatmap(df)

    return {
        "correlation_chart": chart
    }



# -----------------------------------------
# 8. EXPORT GENERATED CHARTS AS PNG IMAGES
# -----------------------------------------

def export_visualization_charts(state: VisualizationState):

    """
    Collect all generated Plotly figures and
    export them as PNG images.
    """

    chart_groups = {
        "Numerical": state.get("numerical_charts", {}),
        "Categorical": state.get("categorical_charts", {}),
        "Scatter": state.get("scatter_charts", {}),
        "Time Series": state.get("time_series_charts", {}),
        "Correlation": state.get("correlation_chart")
    }

    chart_paths = {}

    os.makedirs("outputs/charts", exist_ok=True)

    def collect_figures(value, name):

        figures = []

        if isinstance(value, go.Figure):
            figures.append((name, value))

        elif isinstance(value, dict):

            for key, item in value.items():

                figures.extend(
                    collect_figures(
                        item,
                        f"{name}_{key}"
                    )
                )

        elif isinstance(value, (list, tuple)):

            for index, item in enumerate(value):

                figures.extend(
                    collect_figures(
                        item,
                        f"{name}_{index + 1}"
                    )
                )

        return figures

    try:

        for group_name, group_data in chart_groups.items():

            figures = collect_figures(
                group_data,
                group_name
            )

            for chart_name, figure in figures:

                # Create a safe filename
                safe_name = re.sub(
                    r"[^a-zA-Z0-9_-]+",
                    "_",
                    chart_name
                ).strip("_").lower()

                filename = f"{safe_name}.png"

                image_path = export_chart_as_image(
                    figure,
                    filename,
                    output_dir="outputs/charts"
                )

                chart_paths[chart_name] = image_path

        return {
            "chart_paths": chart_paths,
            "error": ""
        }

    except Exception as e:

        return {
            "chart_paths": chart_paths,
            "error": f"Chart export failed: {str(e)}"
        }



# -----------------------------------------
# 8. BUILD VISUALIZATION WORKFLOW
# -----------------------------------------

def build_visualization_graph():

    workflow = StateGraph(VisualizationState)

    workflow.add_node(
        "identify_columns",
        identify_visualization_columns
    )

    workflow.add_node(
        "numerical_charts",
        generate_numerical_visualizations
    )

    workflow.add_node(
        "categorical_charts",
        generate_categorical_visualizations
    )

    workflow.add_node(
        "scatter_charts",
        generate_scatter_visualizations
    )

    workflow.add_node(
        "time_series_charts",
        generate_time_series_visualizations
    )

    workflow.add_node(
        "correlation_chart",
        generate_correlation_visualization
    )

    workflow.add_node(
    "export_charts",
    export_visualization_charts
    )

    # Define workflow
    workflow.add_edge(START, "identify_columns")

    workflow.add_edge(
        "identify_columns",
        "numerical_charts"
    )

    workflow.add_node(
    "ai_insights",
    generate_visualization_insights
    )

    workflow.add_edge(
        "numerical_charts",
        "categorical_charts"
    )

    workflow.add_edge(
        "categorical_charts",
        "scatter_charts"
    )

    workflow.add_edge(
        "scatter_charts",
        "time_series_charts"
    )

    workflow.add_edge(
        "time_series_charts",
        "correlation_chart"
    )

    workflow.add_edge(
    "correlation_chart",
    "export_charts"
)

    workflow.add_edge(
    "export_charts",
    "ai_insights"
    )

    workflow.add_edge(
    "ai_insights",
    END
    )

    return workflow.compile()


# -----------------------------------------
# 9. EXECUTE VISUALIZATION AGENT
# -----------------------------------------

def run_visualization_agent(df):

    visualization_graph = build_visualization_graph()

    initial_state = {
        "dataframe": df.copy()
    }

    result = visualization_graph.invoke(initial_state)

    result["status"] = "completed"

    return result



# Generate AI-powered visualization insights
def generate_visualization_insights(state):

    try:

        df = state["dataframe"]

        column_types = state.get(
            "column_types", {}
        )

        numerical_charts = state.get(
            "numerical_charts", {}
        )

        categorical_charts = state.get(
            "categorical_charts", {}
        )

        scatter_charts = state.get(
            "scatter_charts", {}
        )

        time_series_charts = state.get(
            "time_series_charts", {}
        )

        # Generate numerical summaries
        numerical_summary = (
            df.describe(include="number").to_dict()
        )

        # Generate categorical summaries
        categorical_summary = {}

        for column in column_types.get(
            "categorical", []
        ):

            categorical_summary[column] = (
                df[column]
                .value_counts()
                .head(10)
                .to_dict()
            )

        # Prepare visualization information
        visualization_information = {

            "Column Types": column_types,

            "Numerical Chart Columns": list(
                numerical_charts.keys()
            ),

            "Categorical Chart Columns": list(
                categorical_charts.keys()
            ),

            "Scatter Plot Combinations": list(
                scatter_charts.keys()
            ),

            "Time Series Combinations": list(
                time_series_charts.keys()
            ),

            "Numerical Summary": numerical_summary,

            "Categorical Summary": categorical_summary
        }

        visualization_text = json.dumps(
            visualization_information,
            default=str,
            indent=2
        )

        prompt = f"""
        You are an expert Data Visualization Analyst.

        Analyze the following dataset visualization information.

        INFORMATION:

        {visualization_text}

        Generate the following insights:

        1. Overall visualization summary.
        2. Numerical distribution observations.
        3. Categorical distribution observations.
        4. Potential relationships between numerical features.
        5. Important patterns that should be investigated.
        6. Recommendations for additional visualizations.
        7. Final observations.

        IMPORTANT:

        - Do not invent chart observations.
        - Use the supplied numerical and categorical summaries.
        - Do not claim to have visually inspected charts.
        - Distinguish actual statistical findings from hypotheses.
        - Mention dataset limitations where appropriate.

        Provide the response using headings and bullet points.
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

