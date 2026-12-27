
import pandas as pd
import numpy as np
import plotly.express as px


# ==========================================
# 1. DETECT COLUMN TYPES
# ==========================================

def get_visualization_columns(df):

    numerical = df.select_dtypes(
        include=np.number
    ).columns.tolist()

    categorical = df.select_dtypes(
        include=["object", "category", "bool", "string"]
    ).columns.tolist()

    date_columns = df.select_dtypes(
        include=["datetime"]
    ).columns.tolist()

    return numerical, categorical, date_columns


# ==========================================
# 2. NUMERICAL VISUALIZATIONS
# ==========================================

def create_numerical_charts(df, column):

    charts = {}

    # Histogram

    charts["Histogram"] = px.histogram(
        df,
        x=column,
        title=f"Distribution of {column}",
        marginal="box"
    )

    # Boxplot

    charts["Boxplot"] = px.box(
        df,
        y=column,
        title=f"Outlier Analysis of {column}"
    )

    # Density plot

    charts["Density Plot"] = px.histogram(
        df,
        x=column,
        histnorm="probability density",
        title=f"Density Distribution of {column}"
    )

    return charts


# ==========================================
# 3. CATEGORICAL VISUALIZATIONS
# ==========================================

def create_categorical_charts(df, column):

    charts = {}

    frequency = df[column].fillna(
        "Missing"
    ).astype(str).value_counts().head(20)

    # Bar chart

    charts["Bar Chart"] = px.bar(
        x=frequency.index,
        y=frequency.values,
        labels={
            "x": column,
            "y": "Frequency"
        },
        title=f"Frequency of {column}"
    )

    # Pie chart

    charts["Pie Chart"] = px.pie(
        values=frequency.values,
        names=frequency.index,
        title=f"Category Distribution of {column}"
    )

    return charts


# ==========================================
# 4. NUMERICAL RELATIONSHIP VISUALIZATION
# ==========================================

def create_scatter_plot(df, x_column, y_column):

    fig = px.scatter(
        df,
        x=x_column,
        y=y_column,
        title=f"{x_column} vs {y_column}",
        trendline="ols"
    )

    return fig


# ==========================================
# 5. DATE BASED VISUALIZATION
# ==========================================

def create_time_series_chart(
    df,
    date_column,
    numerical_column
):

    data = df[[date_column, numerical_column]].copy()

    data[date_column] = pd.to_datetime(
        data[date_column],
        errors="coerce"
    )

    data[numerical_column] = pd.to_numeric(
        data[numerical_column],
        errors="coerce"
    )

    data = data.dropna().sort_values(date_column)

    fig = px.line(
        data,
        x=date_column,
        y=numerical_column,
        title=f"{numerical_column} Over Time",
        markers=True
    )

    return fig


# ==========================================
# 6. CORRELATION HEATMAP
# ==========================================

def create_correlation_heatmap(df):

    numerical_df = df.select_dtypes(
        include=np.number
    )

    if numerical_df.shape[1] < 2:
        return None

    correlation = numerical_df.corr()

    fig = px.imshow(
        correlation,
        text_auto=True,
        color_continuous_scale="RdBu_r",
        zmin=-1,
        zmax=1,
        title="Correlation Heatmap"
    )

    return fig


# ==========================================
# 7. AUTOMATIC VISUALIZATION SUMMARY
# ==========================================

def generate_visualization_summary(df):

    numerical, categorical, dates = (
        get_visualization_columns(df)
    )

    summary = {
        "Numerical Columns": numerical,
        "Categorical Columns": categorical,
        "Date Columns": dates,
        "Available Charts": []
    }

    if numerical:
        summary["Available Charts"].extend([
            "Histogram",
            "Boxplot",
            "Density Plot"
        ])

    if categorical:
        summary["Available Charts"].extend([
            "Bar Chart",
            "Pie Chart"
        ])

    if len(numerical) >= 2:
        summary["Available Charts"].append("Scatter Plot")

    if dates and numerical:
        summary["Available Charts"].append("Time Series")

    if len(numerical) >= 2:
        summary["Available Charts"].append("Correlation Heatmap")

    return summary



import os


def export_chart_as_image(
    fig,
    filename,
    output_dir="outputs/charts"
):
    """
    Export a Plotly figure as a PNG image.
    """

    try:
        # Create output directory
        os.makedirs(output_dir, exist_ok=True)

        # Generate image path
        image_path = os.path.join(
            output_dir,
            filename
        )

        # Export Plotly figure
        fig.write_image(
            image_path,
            format="png",
            width=1200,
            height=700,
            scale=2
        )

        return image_path

    except Exception as e:

        raise RuntimeError(
            f"Chart export failed: {str(e)}"
        )
