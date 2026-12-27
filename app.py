
import streamlit as st
import pandas as pd
import plotly.express as px
from tools.data_profiling import generate_dataset_profile
# ==============================================
# MASTER AGENT INTEGRATION
# ==============================================

from agents.master_agent import run_master_agent
from tools.data_cleaning import (
    detect_missing_values,
    handle_missing_values,
    missing_value_summary
)
from tools.data_cleaning import (
    detect_missing_values,
    handle_missing_values,
    missing_value_summary,
    detect_duplicates,
    remove_duplicates
)
from tools.data_cleaning import (
    detect_missing_values,
    handle_missing_values,
    missing_value_summary,
    detect_duplicates,
    remove_duplicates,
    detect_outliers_iqr,
    detect_outliers_zscore,
    cap_outliers_iqr,
    remove_outliers_iqr
)
from tools.data_type_handler import (
    generate_data_type_report,
    convert_data_type
)
from tools.statistical_analysis import generate_statistical_report
from tools.univariate_bivariate import (
    numerical_univariate_analysis,
    categorical_univariate_analysis,
    numerical_bivariate_analysis,
    categorical_numerical_analysis,
    categorical_bivariate_analysis,
    get_column_types
)
from tools.correlation_analysis import generate_correlation_report
from tools.visualization import (
    get_visualization_columns,
    create_numerical_charts,
    create_categorical_charts,
    create_scatter_plot,
    create_time_series_chart,
    create_correlation_heatmap,
    generate_visualization_summary
)
from tools.export_utils import (
    export_csv,
    export_excel,
    export_analysis_report,
    generate_cleaning_summary,
    export_cleaning_summary
)
# ----------------------------------
# PAGE CONFIGURATION
# ----------------------------------

st.set_page_config(
    page_title="AutoData AI",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ----------------------------------
# CUSTOM APPLICATION HEADER
# ----------------------------------

st.title("🤖 AutoData AI")

st.subheader(
    "Autonomous Multi-Agent Data Cleaning & EDA Platform"
)

st.write(
    "Upload your dataset, analyze data quality, "
    "clean inconsistencies and generate meaningful insights."
)

st.divider()

# ----------------------------------
# SIDEBAR NAVIGATION
# ----------------------------------

st.sidebar.title("Navigation")

menu = st.sidebar.radio(
    "Select Module",
    [
        "Dashboard",
        "Dataset Upload",
        "Data Profiling",
        "Data Cleaning",
        "Data Type Correction",
        "Statistical Analysis",
        "Univariate & Bivariate Analysis",
        "Correlation Analysis",
        "Visualizations",
        "Exploratory Data Analysis",
        "AI Agent Workflow",
        "Analysis History",
        "Download Results"
    ]
)

# ----------------------------------
# DASHBOARD
# ----------------------------------

if menu == "Dashboard":

    st.header("Welcome to AutoData AI")

    st.write(
        "Your intelligent platform for automated "
        "data processing and exploratory data analysis."
    )

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Datasets", "0")
    col2.metric("Processed Datasets", "0")
    col3.metric("AI Agents", "6")

    st.info(
        "Start by selecting Dataset Upload from the sidebar."
    )

# ----------------------------------
# DATASET UPLOAD
# ----------------------------------


elif menu == "Dataset Upload":

    st.header("Upload Your Dataset")

    uploaded_file = st.file_uploader(
        "Choose CSV or Excel file",
        type=["csv", "xlsx"]
    )

    if uploaded_file is not None:

        try:

            if uploaded_file.name.lower().endswith(".csv"):
                df = pd.read_csv(uploaded_file)
            else:
                df = pd.read_excel(uploaded_file)

            st.success("Dataset uploaded successfully!")

            # Dataset preview
            st.subheader("Dataset Preview")
            st.dataframe(df.head(10), use_container_width=True)

            # Generate profile
            profile = generate_dataset_profile(df)

            # Overview metrics
            st.subheader("Dataset Overview")

            col1, col2, col3, col4 = st.columns(4)

            col1.metric(
                "Total Rows",
                profile["overview"]["Total Rows"]
            )

            col2.metric(
                "Total Columns",
                profile["overview"]["Total Columns"]
            )

            col3.metric(
                "Missing Values",
                profile["overview"]["Total Missing Values"]
            )

            col4.metric(
                "Duplicate Rows",
                profile["overview"]["Duplicate Rows"]
            )

            # Column information
            st.subheader("Column Information")
            st.dataframe(
                profile["columns"],
                use_container_width=True
            )

            # Numerical analysis
            st.subheader("Numerical Statistics")
            st.dataframe(
                profile["numerical"],
                use_container_width=True
            )

            # Categorical analysis
            st.subheader("Categorical Analysis")
            st.dataframe(
                profile["categorical"],
                use_container_width=True
            )

            # Missing values
            st.subheader("Missing Value Analysis")

            if profile["missing"].empty:
                st.success("No missing values found!")
            else:
                st.dataframe(
                    profile["missing"],
                    use_container_width=True
                )

            # Duplicate analysis
            st.subheader("Duplicate Analysis")
            st.write(profile["duplicates"])

        except Exception as e:

            st.error(f"Error processing dataset: {e}")


# ----------------------------------
# OTHER MODULES - COMING SOON
# ----------------------------------

elif menu == "Data Profiling":

    st.header("Data Profiling")
    st.info("Dataset profiling functionality will be implemented in Step 3.")



# ==============================================
# DATA CLEANING MODULE
# ==============================================

elif menu == "Data Cleaning":

    st.header("Data Cleaning & Preprocessing")

    uploaded_file = st.file_uploader(
        "Upload CSV or Excel Dataset",
        type=["csv", "xlsx"],
        key="cleaning_upload"
    )

    if uploaded_file is not None:

        try:

            # ----------------------------------
            # 1. READ DATASET
            # ----------------------------------

            if uploaded_file.name.lower().endswith(".csv"):
                df = pd.read_csv(uploaded_file)

            else:
                df = pd.read_excel(uploaded_file)

            # ----------------------------------
            # 2. INITIALIZE WORKING DATAFRAME
            # ----------------------------------

            file_signature = (
                uploaded_file.name,
                uploaded_file.getvalue()
            )

            if st.session_state.get("cleaning_file") != file_signature:

                st.session_state["cleaning_file"] = file_signature
                st.session_state["original_df"] = df.copy()
                st.session_state["cleaned_df"] = df.copy()

            working_df = st.session_state["cleaned_df"].copy()

            st.success("Dataset loaded successfully!")

            st.subheader("Original Dataset")

            st.dataframe(
                st.session_state["original_df"].head(10),
                use_container_width=True
            )

            st.subheader("Current Dataset Overview")

            col1, col2, col3 = st.columns(3)

            col1.metric("Total Rows", len(working_df))
            col2.metric("Total Columns", len(working_df.columns))
            col3.metric(
                "Missing Values",
                int(working_df.isnull().sum().sum())
            )

            # ==================================
            # 3. MISSING VALUE HANDLING
            # ==================================

            st.divider()

            st.header("1. Missing Value Detection & Handling")

            missing_data = detect_missing_values(working_df)

            if missing_data.empty:

                st.success("No missing values detected!")

            else:

                st.subheader("Missing Value Report")

                st.dataframe(
                    missing_data,
                    use_container_width=True
                )

                strategies = {}

                st.subheader("Select Cleaning Strategies")

                for column in missing_data["Column"]:

                    if pd.api.types.is_numeric_dtype(
                        working_df[column]
                    ):

                        options = [
                            "Mean",
                            "Median",
                            "Mode",
                            "Constant",
                            "Forward Fill",
                            "Backward Fill"
                        ]

                    else:

                        options = [
                            "Mode",
                            "Constant",
                            "Forward Fill",
                            "Backward Fill"
                        ]

                    strategies[column] = st.selectbox(
                        f"Strategy for {column}",
                        options,
                        key=f"missing_{column}"
                    )

                if st.button("Apply Missing Value Handling"):

                    cleaned_df, log = handle_missing_values(
                        working_df,
                        strategies
                    )

                    st.session_state["cleaned_df"] = cleaned_df

                    summary = missing_value_summary(
                        working_df,
                        cleaned_df
                    )

                    st.success("Missing-value handling completed!")

                    col1, col2, col3 = st.columns(3)

                    col1.metric(
                        "Missing Before",
                        summary["Missing Values Before"]
                    )

                    col2.metric(
                        "Missing After",
                        summary["Missing Values After"]
                    )

                    col3.metric(
                        "Values Filled",
                        summary["Total Values Filled"]
                    )

                    st.subheader("Cleaning Log")

                    st.dataframe(
                        log,
                        use_container_width=True
                    )

                    st.rerun()

            # Refresh working dataset after any cleaning action

            working_df = st.session_state["cleaned_df"].copy()

            # ==================================
            # 4. DUPLICATE DETECTION & REMOVAL
            # ==================================

            st.divider()

            st.header("2. Duplicate Detection & Removal")

            duplicate_result = detect_duplicates(working_df)

            col1, col2 = st.columns(2)

            col1.metric(
                "Duplicate Rows",
                duplicate_result["total_duplicates"]
            )

            col2.metric(
                "Duplicate Percentage",
                f'{duplicate_result["duplicate_percentage"]}%'
            )

            if duplicate_result["total_duplicates"] > 0:

                st.subheader("Detected Duplicate Records")

                st.dataframe(
                    duplicate_result["duplicate_rows"],
                    use_container_width=True
                )

                keep_option = st.selectbox(
                    "Choose duplicate handling method",
                    ["first", "last", "False"],
                    key="duplicate_keep"
                )

                if st.button("Remove Duplicate Records"):

                    keep_value = (
                        False if keep_option == "False"
                        else keep_option
                    )

                    cleaned_df, log = remove_duplicates(
                        working_df,
                        keep_value
                    )

                    st.session_state["cleaned_df"] = cleaned_df

                    st.success("Duplicate removal completed!")

                    st.subheader("Duplicate Cleaning Report")

                    st.json(log)

                    st.rerun()

            else:

                st.success("No duplicate records found!")

            # Refresh working dataset

            working_df = st.session_state["cleaned_df"].copy()

            # ==================================
            # 5. OUTLIER DETECTION & TREATMENT
            # ==================================

            st.divider()

            st.header("3. Outlier Detection & Treatment")

            numerical_columns = working_df.select_dtypes(
                include="number"
            ).columns.tolist()

            if not numerical_columns:

                st.info("No numerical columns available.")

            else:

                selected_column = st.selectbox(
                    "Select Numerical Column",
                    numerical_columns,
                    key="outlier_column"
                )

                method = st.selectbox(
                    "Select Detection Method",
                    ["IQR", "Z-Score"],
                    key="outlier_method"
                )

                # ----------------------------------
                # DETECT OUTLIERS
                # ----------------------------------

                if method == "IQR":

                    result = detect_outliers_iqr(
                        working_df,
                        selected_column
                    )

                else:

                    result = detect_outliers_zscore(
                        working_df,
                        selected_column
                    )

                # ----------------------------------
                # VISUALIZE OUTLIERS
                # ----------------------------------

                st.subheader("Outlier Visualization")

                fig = px.box(
                    working_df,
                    y=selected_column,
                    title=f"Outlier Analysis: {selected_column}"
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

                # ----------------------------------
                # DISPLAY DETECTION RESULTS
                # ----------------------------------

                st.subheader("Outlier Detection Results")

                st.metric(
                    "Detected Outliers",
                    result["outlier_count"]
                )

                if method == "IQR":

                    st.write(
                        "Lower Bound:",
                        result["lower_bound"]
                    )

                    st.write(
                        "Upper Bound:",
                        result["upper_bound"]
                    )

                if result["outlier_count"] > 0:

                    st.warning(
                        "Potential outliers detected. "
                        "Review the values before treatment."
                    )

                    # ----------------------------------
                    # SELECT TREATMENT
                    # ----------------------------------

                    treatment = st.selectbox(
                        "Select Outlier Treatment",
                        [
                            "Cap using IQR",
                            "Remove detected outliers"
                        ] if method == "IQR" else [
                            "Remove detected outliers"
                        ],
                        key="outlier_treatment"
                    )

                    if st.button("Apply Outlier Treatment"):

                        if treatment == "Cap using IQR":

                            cleaned_df = cap_outliers_iqr(
                                working_df,
                                selected_column
                            )

                        else:

                            cleaned_df = working_df.drop(
                                index=result["outlier_indices"]
                            ).reset_index(drop=True)

                        st.session_state["cleaned_df"] = cleaned_df

                        st.success(
                            "Outlier treatment completed!"
                        )

                        st.write(
                            "Rows before treatment:",
                            len(working_df)
                        )

                        st.write(
                            "Rows after treatment:",
                            len(cleaned_df)
                        )

                        st.rerun()

                else:

                    st.success("No outliers detected!")

            # ==================================
            # 6. FINAL CLEANED DATASET
            # ==================================

            st.divider()

            st.header("Final Cleaned Dataset")

            final_df = st.session_state["cleaned_df"]

            st.dataframe(
                final_df.head(20),
                use_container_width=True
            )

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Final Rows",
                len(final_df)
            )

            col2.metric(
                "Final Columns",
                len(final_df.columns)
            )

            col3.metric(
                "Remaining Missing Values",
                int(final_df.isnull().sum().sum())
            )

            # ----------------------------------
            # DOWNLOAD FINAL DATASET
            # ----------------------------------

            csv_data = final_df.to_csv(
                index=False
            ).encode("utf-8")

            st.download_button(
                label="Download Final Cleaned Dataset",
                data=csv_data,
                file_name="AutoData_AI_Cleaned_Dataset.csv",
                mime="text/csv"
            )

        except Exception as e:

            st.error(f"Data cleaning error: {e}")

    else:

        st.info("Upload a dataset to begin data cleaning.")





# ==============================================
# DATA TYPE DETECTION AND CORRECTION
# ==============================================

elif menu == "Data Type Correction":

    st.header("Automatic Data Type Detection & Correction")

    uploaded_file = st.file_uploader(
        "Upload CSV or Excel Dataset",
        type=["csv", "xlsx"],
        key="datatype_upload"
    )

    if uploaded_file is not None:

        try:

            if uploaded_file.name.lower().endswith(".csv"):
                df = pd.read_csv(uploaded_file)
            else:
                df = pd.read_excel(uploaded_file)

            st.subheader("Original Dataset")

            st.dataframe(
                df.head(10),
                use_container_width=True
            )

            # Generate data type report

            report = generate_data_type_report(df)

            st.subheader("Current Data Types")

            st.dataframe(
                report["current_types"],
                use_container_width=True
            )

            # Numeric candidates

            st.subheader("Possible Numeric Columns")

            if report["numeric_candidates"].empty:

                st.info("No numeric candidates detected.")

            else:

                st.dataframe(
                    report["numeric_candidates"],
                    use_container_width=True
                )

            # Date candidates

            st.subheader("Possible Date Columns")

            if report["date_candidates"].empty:

                st.info("No date candidates detected.")

            else:

                st.dataframe(
                    report["date_candidates"],
                    use_container_width=True
                )

            # Select conversion

            st.divider()

            st.subheader("Convert Data Types")

            selected_column = st.selectbox(
                "Select Column",
                df.columns.tolist(),
                key="datatype_column"
            )

            target_type = st.selectbox(
                "Select Target Data Type",
                [
                    "Integer",
                    "Float",
                    "String",
                    "Category",
                    "Date",
                    "Boolean"
                ],
                key="datatype_target"
            )

            if st.button("Convert Data Type"):

                converted_df = convert_data_type(
                    df,
                    selected_column,
                    target_type
                )

                st.success(
                    f"{selected_column} converted successfully!"
                )

                st.write(
                    "New Data Type:",
                    converted_df[selected_column].dtype
                )

                st.dataframe(
                    converted_df.head(10),
                    use_container_width=True
                )

                st.download_button(
                    "Download Converted Dataset",
                    data=converted_df.to_csv(
                        index=False
                    ).encode("utf-8"),
                    file_name="datatype_corrected_dataset.csv",
                    mime="text/csv"
                )

        except Exception as e:

            st.error(f"Data type correction error: {e}")

    else:

        st.info("Upload a dataset to detect and correct data types.")

            

# ==============================================
# STATISTICAL ANALYSIS MODULE
# ==============================================

elif menu == "Statistical Analysis":

    st.header("Statistical Analysis")

    uploaded_file = st.file_uploader(
        "Upload CSV or Excel Dataset",
        type=["csv", "xlsx"],
        key="statistics_upload"
    )

    if uploaded_file is not None:

        try:

            # Read dataset

            if uploaded_file.name.lower().endswith(".csv"):
                df = pd.read_csv(uploaded_file)

            else:
                df = pd.read_excel(uploaded_file)

            st.success("Dataset loaded successfully!")

            st.subheader("Dataset Preview")

            st.dataframe(
                df.head(10),
                use_container_width=True
            )

            # Generate statistical report

            report = generate_statistical_report(df)

            # ==================================
            # DESCRIPTIVE STATISTICS
            # ==================================

            st.divider()

            st.subheader("1. Descriptive Statistics")

            if report["descriptive"].empty:

                st.info("No numerical columns available.")

            else:

                st.dataframe(
                    report["descriptive"],
                    use_container_width=True
                )

            # ==================================
            # CENTRAL TENDENCY
            # ==================================

            st.divider()

            st.subheader("2. Central Tendency")

            st.dataframe(
                report["central_tendency"],
                use_container_width=True
            )

            # ==================================
            # DISPERSION
            # ==================================

            st.divider()

            st.subheader("3. Measures of Dispersion")

            st.dataframe(
                report["dispersion"],
                use_container_width=True
            )

            # ==================================
            # DISTRIBUTION
            # ==================================

            st.divider()

            st.subheader("4. Distribution Analysis")

            st.dataframe(
                report["distribution"],
                use_container_width=True
            )

            # ==================================
            # CATEGORICAL STATISTICS
            # ==================================

            st.divider()

            st.subheader("5. Categorical Statistics")

            if report["categorical"].empty:

                st.info("No categorical columns available.")

            else:

                st.dataframe(
                    report["categorical"],
                    use_container_width=True
                )

        except Exception as e:

            st.error(f"Statistical analysis error: {e}")

    else:

        st.info("Upload a dataset to begin statistical analysis.")



# ==============================================
# UNIVARIATE AND BIVARIATE ANALYSIS
# ==============================================

elif menu == "Univariate & Bivariate Analysis":

    st.header("Univariate & Bivariate Analysis")

    uploaded_file = st.file_uploader(
        "Upload CSV or Excel Dataset",
        type=["csv", "xlsx"],
        key="univariate_upload"
    )

    if uploaded_file is not None:

        try:

            if uploaded_file.name.lower().endswith(".csv"):
                df = pd.read_csv(uploaded_file)
            else:
                df = pd.read_excel(uploaded_file)

            st.success("Dataset loaded successfully!")

            st.subheader("Dataset Preview")

            st.dataframe(
                df.head(10),
                use_container_width=True
            )

            numerical_columns, categorical_columns = (
                get_column_types(df)
            )

            # ==================================
            # UNIVARIATE ANALYSIS
            # ==================================

            st.divider()

            st.header("1. Univariate Analysis")

            analysis_type = st.selectbox(
                "Select Analysis Type",
                ["Numerical", "Categorical"]
            )

            if analysis_type == "Numerical":

                if numerical_columns:

                    selected_column = st.selectbox(
                        "Select Numerical Column",
                        numerical_columns,
                        key="uni_numeric"
                    )

                    result = numerical_univariate_analysis(
                        df,
                        selected_column
                    )

                    st.subheader("Statistical Summary")

                    st.json(result)

                    fig = px.histogram(
                        df,
                        x=selected_column,
                        title=f"Distribution of {selected_column}",
                        marginal="box"
                    )

                    st.plotly_chart(
                        fig,
                        use_container_width=True
                    )

                else:

                    st.info("No numerical columns found.")

            else:

                if categorical_columns:

                    selected_column = st.selectbox(
                        "Select Categorical Column",
                        categorical_columns,
                        key="uni_category"
                    )

                    result = categorical_univariate_analysis(
                        df,
                        selected_column
                    )

                    st.subheader("Frequency Distribution")

                    st.dataframe(
                        result,
                        use_container_width=True
                    )

                    fig = px.bar(
                        result.reset_index(),
                        x=selected_column,
                        y="Frequency",
                        title=f"Frequency of {selected_column}"
                    )

                    st.plotly_chart(
                        fig,
                        use_container_width=True
                    )

                else:

                    st.info("No categorical columns found.")

            # ==================================
            # BIVARIATE ANALYSIS
            # ==================================

            st.divider()

            st.header("2. Bivariate Analysis")

            relationship = st.selectbox(
                "Select Variable Combination",
                [
                    "Numerical vs Numerical",
                    "Categorical vs Numerical",
                    "Categorical vs Categorical"
                ]
            )

            # Numerical vs Numerical

            if relationship == "Numerical vs Numerical":

                if len(numerical_columns) >= 2:

                    col1, col2 = st.columns(2)

                    with col1:

                        x_column = st.selectbox(
                            "Select X Variable",
                            numerical_columns,
                            key="bi_x"
                        )

                    with col2:

                        y_options = [
                            c for c in numerical_columns
                            if c != x_column
                        ]

                        y_column = st.selectbox(
                            "Select Y Variable",
                            y_options,
                            key="bi_y"
                        )

                    result = numerical_bivariate_analysis(
                        df,
                        x_column,
                        y_column
                    )

                    st.subheader("Relationship Statistics")

                    st.json(result)

                    fig = px.scatter(
                        df,
                        x=x_column,
                        y=y_column,
                        title=f"{x_column} vs {y_column}",
                        trendline="ols"
                    )

                    st.plotly_chart(
                        fig,
                        use_container_width=True
                    )

                else:

                    st.info(
                        "At least two numerical columns are required."
                    )

            # Categorical vs Numerical

            elif relationship == "Categorical vs Numerical":

                if categorical_columns and numerical_columns:

                    cat_column = st.selectbox(
                        "Select Categorical Variable",
                        categorical_columns,
                        key="bi_cat"
                    )

                    num_column = st.selectbox(
                        "Select Numerical Variable",
                        numerical_columns,
                        key="bi_num"
                    )

                    result = categorical_numerical_analysis(
                        df,
                        cat_column,
                        num_column
                    )

                    st.subheader("Group Statistics")

                    st.dataframe(
                        result,
                        use_container_width=True
                    )

                    fig = px.box(
                        df,
                        x=cat_column,
                        y=num_column,
                        title=f"{num_column} by {cat_column}"
                    )

                    st.plotly_chart(
                        fig,
                        use_container_width=True
                    )

                else:

                    st.info(
                        "You need at least one categorical "
                        "and one numerical column."
                    )

            # Categorical vs Categorical

            else:

                if len(categorical_columns) >= 2:

                    col1, col2 = st.columns(2)

                    with col1:

                        first_column = st.selectbox(
                            "First Categorical Variable",
                            categorical_columns,
                            key="cat_first"
                        )

                    with col2:

                        second_options = [
                            c for c in categorical_columns
                            if c != first_column
                        ]

                        second_column = st.selectbox(
                            "Second Categorical Variable",
                            second_options,
                            key="cat_second"
                        )

                    result = categorical_bivariate_analysis(
                        df,
                        first_column,
                        second_column
                    )

                    st.subheader("Cross Tabulation")

                    st.dataframe(
                        result,
                        use_container_width=True
                    )

                    fig = px.bar(
                        df,
                        x=first_column,
                        color=second_column,
                        barmode="group",
                        title="Categorical Relationship"
                    )

                    st.plotly_chart(
                        fig,
                        use_container_width=True
                    )

                else:

                    st.info(
                        "At least two categorical columns are required."
                    )

        except Exception as e:

            st.error(f"Analysis error: {e}")

    else:

        st.info("Upload a dataset to start the analysis.")


# ==============================================
# CORRELATION ANALYSIS MODULE
# ==============================================

elif menu == "Correlation Analysis":

    st.header("Correlation Analysis")

    uploaded_file = st.file_uploader(
        "Upload CSV or Excel Dataset",
        type=["csv", "xlsx"],
        key="correlation_upload"
    )

    if uploaded_file is not None:

        try:

            if uploaded_file.name.lower().endswith(".csv"):
                df = pd.read_csv(uploaded_file)
            else:
                df = pd.read_excel(uploaded_file)

            st.success("Dataset loaded successfully!")

            st.subheader("Dataset Preview")

            st.dataframe(
                df.head(10),
                use_container_width=True
            )

            # Generate correlation report

            report = generate_correlation_report(df)

            # ==================================
            # PEARSON CORRELATION
            # ==================================

            st.divider()

            st.subheader("1. Pearson Correlation")

            if report["pearson"].empty:

                st.info(
                    "At least two varying numerical columns "
                    "are required."
                )

            else:

                st.dataframe(
                    report["pearson"],
                    use_container_width=True
                )

                fig = px.imshow(
                    report["pearson"],
                    text_auto=True,
                    color_continuous_scale="RdBu_r",
                    zmin=-1,
                    zmax=1,
                    title="Pearson Correlation Heatmap"
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

            # ==================================
            # SPEARMAN CORRELATION
            # ==================================

            st.divider()

            st.subheader("2. Spearman Correlation")

            if report["spearman"].empty:

                st.info("Insufficient numerical columns.")

            else:

                st.dataframe(
                    report["spearman"],
                    use_container_width=True
                )

                fig = px.imshow(
                    report["spearman"],
                    text_auto=True,
                    color_continuous_scale="RdBu_r",
                    zmin=-1,
                    zmax=1,
                    title="Spearman Correlation Heatmap"
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

            # ==================================
            # KENDALL CORRELATION
            # ==================================

            st.divider()

            st.subheader("3. Kendall Correlation")

            if report["kendall"].empty:

                st.info("Insufficient numerical columns.")

            else:

                st.dataframe(
                    report["kendall"],
                    use_container_width=True
                )

                fig = px.imshow(
                    report["kendall"],
                    text_auto=True,
                    color_continuous_scale="RdBu_r",
                    zmin=-1,
                    zmax=1,
                    title="Kendall Correlation Heatmap"
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

            # ==================================
            # STRONG CORRELATIONS
            # ==================================

            st.divider()

            st.subheader("4. Strong Correlation Analysis")

            if report["strong_correlations"].empty:

                st.info(
                    "No strong Pearson correlations found "
                    "at the 0.7 threshold."
                )

            else:

                st.dataframe(
                    report["strong_correlations"],
                    use_container_width=True
                )

        except Exception as e:

            st.error(f"Correlation analysis error: {e}")

    else:

        st.info("Upload a dataset to begin correlation analysis.")


# ==============================================
# AUTOMATED VISUALIZATION MODULE
# ==============================================

elif menu == "Visualizations":

    st.header("Automated Data Visualization")

    uploaded_file = st.file_uploader(
        "Upload CSV or Excel Dataset",
        type=["csv", "xlsx"],
        key="visualization_upload"
    )

    if uploaded_file is not None:

        try:

            # Read dataset

            if uploaded_file.name.lower().endswith(".csv"):
                df = pd.read_csv(uploaded_file)
            else:
                df = pd.read_excel(uploaded_file)

            st.success("Dataset loaded successfully!")

            st.subheader("Dataset Preview")

            st.dataframe(
                df.head(10),
                use_container_width=True
            )

            # Detect column types

            numerical, categorical, dates = (
                get_visualization_columns(df)
            )

            # Generate visualization summary

            summary = generate_visualization_summary(df)

            st.subheader("Available Visualizations")

            st.write(summary)

            # ==================================
            # NUMERICAL VISUALIZATIONS
            # ==================================

            st.divider()

            st.subheader("1. Numerical Visualizations")

            if numerical:

                selected_column = st.selectbox(
                    "Select Numerical Column",
                    numerical,
                    key="visual_num"
                )

                charts = create_numerical_charts(
                    df,
                    selected_column
                )

                for chart_name, chart in charts.items():

                    st.write(f"### {chart_name}")

                    st.plotly_chart(
                        chart,
                        use_container_width=True
                    )

            else:

                st.info("No numerical columns found.")

            # ==================================
            # CATEGORICAL VISUALIZATIONS
            # ==================================

            st.divider()

            st.subheader("2. Categorical Visualizations")

            if categorical:

                selected_category = st.selectbox(
                    "Select Categorical Column",
                    categorical,
                    key="visual_cat"
                )

                charts = create_categorical_charts(
                    df,
                    selected_category
                )

                for chart_name, chart in charts.items():

                    st.write(f"### {chart_name}")

                    st.plotly_chart(
                        chart,
                        use_container_width=True
                    )

            else:

                st.info("No categorical columns found.")

            # ==================================
            # SCATTER PLOT
            # ==================================

            st.divider()

            st.subheader("3. Numerical Relationship")

            if len(numerical) >= 2:

                col1, col2 = st.columns(2)

                with col1:

                    x_column = st.selectbox(
                        "X Axis",
                        numerical,
                        key="visual_x"
                    )

                with col2:

                    y_options = [
                        c for c in numerical
                        if c != x_column
                    ]

                    y_column = st.selectbox(
                        "Y Axis",
                        y_options,
                        key="visual_y"
                    )

                fig = create_scatter_plot(
                    df,
                    x_column,
                    y_column
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

            else:

                st.info(
                    "At least two numerical columns are required."
                )

            # ==================================
            # TIME SERIES VISUALIZATION
            # ==================================

            st.divider()

            st.subheader("4. Time Series Visualization")

            if dates and numerical:

                date_column = st.selectbox(
                    "Select Date Column",
                    dates,
                    key="visual_date"
                )

                value_column = st.selectbox(
                    "Select Numerical Column",
                    numerical,
                    key="visual_time_num"
                )

                fig = create_time_series_chart(
                    df,
                    date_column,
                    value_column
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

            else:

                st.info(
                    "A date column and a numerical column "
                    "are required for time series analysis."
                )

            # ==================================
            # CORRELATION HEATMAP
            # ==================================

            st.divider()

            st.subheader("5. Correlation Heatmap")

            heatmap = create_correlation_heatmap(df)

            if heatmap is not None:

                st.plotly_chart(
                    heatmap,
                    use_container_width=True
                )

            else:

                st.info(
                    "At least two numerical columns are required."
                )

        except Exception as e:

            st.error(f"Visualization error: {e}")

    else:

        st.info("Upload a dataset to generate visualizations.")





elif menu == "Exploratory Data Analysis":

    st.header("Exploratory Data Analysis")
    st.info("EDA functionality will be implemented soon.")

elif menu == "Visualizations":

    st.header("Data Visualizations")
    st.info("Automated visualization functionality will be implemented soon.")



# ==============================================
# AI AGENT WORKFLOW MODULE
# ==============================================

elif menu == "AI Agent Workflow":

    import os

    st.header("Autonomous AI Agent Workflow")

    st.write(
        "Upload your dataset and let AutoData AI automatically "
        "perform data profiling, cleaning, EDA, visualization, "
        "report generation and email delivery."
    )

    st.divider()

    # ------------------------------------------
    # 1. DATASET UPLOAD
    # ------------------------------------------

    st.subheader("1. Upload Dataset")

    uploaded_file = st.file_uploader(
        "Choose CSV or Excel Dataset",
        type=["csv", "xlsx"],
        key="master_agent_upload"
    )

    if uploaded_file is not None:

        try:

            # Read uploaded dataset
            if uploaded_file.name.lower().endswith(".csv"):
                df = pd.read_csv(uploaded_file)
            else:
                df = pd.read_excel(uploaded_file)

            if df.empty:
                st.warning("The uploaded dataset is empty.")

            else:

                st.success("Dataset uploaded successfully!")

                # Save original dataset in session state
                st.session_state["master_original_df"] = df.copy()
                st.session_state["master_dataset_name"] = uploaded_file.name

                # Dataset preview
                st.subheader("Original Dataset Preview")

                st.dataframe(
                    df.head(10),
                    use_container_width=True
                )

                # Dataset information
                col1, col2, col3, col4 = st.columns(4)

                col1.metric("Total Rows", len(df))
                col2.metric("Total Columns", len(df.columns))
                col3.metric(
                    "Missing Values",
                    int(df.isnull().sum().sum())
                )
                col4.metric(
                    "Duplicate Rows",
                    int(df.duplicated().sum())
                )

                st.divider()

                # ------------------------------------------
                # 2. EMAIL CONFIGURATION
                # ------------------------------------------

                st.subheader("2. Email Configuration")

                recipient = st.text_input(
                    "Enter Recipient Email Address",
                    placeholder="example@gmail.com",
                    key="master_recipient"
                )

                st.info(
                    "After successful analysis, the cleaned dataset, "
                    "Excel file, PDF report and generated charts "
                    "will be sent to this email address."
                )

                st.divider()

                # ------------------------------------------
                # 3. EXECUTE MASTER AGENT
                # ------------------------------------------

                st.subheader("3. Execute AI Agents")

                if st.button(
                    "Run Complete AI Analysis",
                    type="primary",
                    use_container_width=True
                ):

                    if not recipient or "@" not in recipient:
                        st.error(
                            "Please enter a valid recipient email address."
                        )

                    else:

                        try:

                            with st.spinner(
                                "AutoData AI agents are processing "
                                "your dataset. Please wait..."
                            ):

                                result = run_master_agent(
                                    df=df.copy(),
                                    recipient=recipient,
                                    attachment_paths=[]
                                )

                            # Store complete workflow result
                            st.session_state["master_result"] = result

                            if result.get("status") == "completed":

                                st.success(
                                    "Complete AI Agent Workflow "
                                    "executed successfully!"
                                )

                            else:

                                st.error(
                                    "AI Agent Workflow failed: "
                                    + str(result.get("error", "Unknown error"))
                                )

                        except Exception as e:

                            st.error(
                                f"Master Agent execution error: {str(e)}"
                            )

                # ------------------------------------------
                # 4. DISPLAY WORKFLOW RESULTS
                # ------------------------------------------

                if "master_result" in st.session_state:

                    result = st.session_state["master_result"]

                    st.divider()

                    st.subheader("4. Workflow Execution Status")

                    if result.get("status") == "completed":

                        st.success("All workflow stages completed.")

                    else:

                        st.error(
                            result.get("error", "Workflow failed.")
                        )

                    execution_log = result.get("execution_log", [])

                    for step in execution_log:

                        st.write("✅ " + str(step))

                    # ------------------------------------------
                    # 5. CLEANED DATASET
                    # ------------------------------------------

                    st.divider()

                    st.subheader("5. Cleaned Dataset")

                    cleaned_df = result.get("cleaned_dataframe")

                    if cleaned_df is not None:

                        st.dataframe(
                            cleaned_df,
                            use_container_width=True
                        )

                        col1, col2, col3 = st.columns(3)

                        col1.metric("Final Rows", len(cleaned_df))
                        col2.metric("Final Columns", len(cleaned_df.columns))
                        col3.metric(
                            "Remaining Missing Values",
                            int(cleaned_df.isnull().sum().sum())
                        )

                    # ------------------------------------------
                    # 6. AI GENERATED REPORT
                    # ------------------------------------------

                    st.divider()

                    st.subheader("6. AI-Generated Analysis Report")

                    report_result = result.get("report_result", {})

                    report = report_result.get("report", {})

                    ai_summary = report.get(
                        "AI_Executive_Summary",
                        ""
                    )

                    if ai_summary:

                        st.markdown(ai_summary)

                    else:

                        st.info("AI report is not available.")

                    # ------------------------------------------
                    # 7. EMAIL STATUS
                    # ------------------------------------------

                    st.divider()

                    st.subheader("7. Email Delivery Status")

                    email_result = result.get("email_result", {})

                    email_status = email_result.get("status", "unknown")

                    if email_status == "sent":

                        st.success(
                            "Gmail SMTP accepted the email for sending."
                        )

                        st.write(
                            "Recipient:",
                            email_result.get("smtp_result", {}).get(
                                "recipient",
                                recipient
                            )
                        )

                    else:

                        st.warning(
                            "Email status: " + str(email_status)
                        )

                        if email_result.get("error"):
                            st.error(email_result["error"])

                    # ------------------------------------------
                    # 8. DOWNLOAD GENERATED FILES
                    # ------------------------------------------

                    st.divider()

                    st.subheader("8. Download Generated Files")

                    attachment_paths = result.get(
                        "attachment_paths",
                        []
                    )

                    if attachment_paths:

                        for index, file_path in enumerate(
                            attachment_paths
                        ):

                            if os.path.isfile(file_path):

                                file_name = os.path.basename(file_path)

                                with open(file_path, "rb") as file:
                                    file_data = file.read()

                                if file_name.endswith(".csv"):
                                    mime_type = "text/csv"

                                elif file_name.endswith(".xlsx"):
                                    mime_type = (
                                        "application/vnd.openxmlformats-officedocument."
                                        "spreadsheetml.sheet"
                                    )

                                elif file_name.endswith(".pdf"):
                                    mime_type = "application/pdf"

                                elif file_name.endswith(".png"):
                                    mime_type = "image/png"

                                else:
                                    mime_type = "application/octet-stream"

                                st.download_button(
                                    label=f"Download {file_name}",
                                    data=file_data,
                                    file_name=file_name,
                                    mime=mime_type,
                                    key=f"master_download_{index}"
                                )

                            else:

                                st.warning(
                                    f"Generated file not found: {file_path}"
                                )

                    else:

                        st.info("No generated attachments available.")

                    # ------------------------------------------
                    # 9. GENERATED VISUALIZATIONS
                    # ------------------------------------------

                    st.divider()

                    st.subheader("9. Generated Visualization Charts")

                    visualization_result = result.get(
                        "visualization_result",
                        {}
                    )

                    chart_paths = visualization_result.get(
                        "chart_paths",
                        {}
                    )

                    if chart_paths:

                        with st.expander(
                            "View All Generated Charts",
                            expanded=False
                        ):

                            for chart_name, chart_path in chart_paths.items():

                                if os.path.isfile(chart_path):

                                    st.write(f"**{chart_name}**")

                                    st.image(
                                        chart_path,
                                        use_container_width=True
                                    )

                    else:

                        st.info("No visualization charts available.")

        except Exception as e:

            st.error(
                f"Dataset processing error: {str(e)}"
            )

    else:

        st.info(
            "Upload a CSV or Excel dataset to start the "
            "complete AI Agent workflow."
        )


# ==============================================
# DOWNLOAD AND EXPORT RESULTS
# ==============================================

elif menu == "Download Results":

    st.header("Download & Export Results")

    # Check whether a dataset has been cleaned

    if "cleaned_df" not in st.session_state:

        st.info(
            "Please visit Data Cleaning and upload "
            "a dataset before downloading results."
        )

    else:

        original_df = st.session_state["original_df"]

        cleaned_df = st.session_state["cleaned_df"]

        st.success("Your dataset is ready for export!")

        # ==================================
        # 1. DATASET COMPARISON
        # ==================================

        st.subheader("1. Dataset Comparison")

        col1, col2 = st.columns(2)

        with col1:

            st.write("Original Dataset")

            st.metric("Rows", len(original_df))

            st.metric(
                "Missing Values",
                int(original_df.isnull().sum().sum())
            )

        with col2:

            st.write("Cleaned Dataset")

            st.metric("Rows", len(cleaned_df))

            st.metric(
                "Missing Values",
                int(cleaned_df.isnull().sum().sum())
            )

        st.divider()

        # ==================================
        # 2. CLEANED DATASET PREVIEW
        # ==================================

        st.subheader("2. Final Cleaned Dataset")

        st.dataframe(
            cleaned_df.head(20),
            use_container_width=True
        )

        # ==================================
        # 3. DOWNLOAD CSV
        # ==================================

        st.divider()

        st.subheader("3. Download CSV")

        csv_file = export_csv(cleaned_df)

        st.download_button(
            label="Download Cleaned CSV",
            data=csv_file,
            file_name="AutoData_AI_Cleaned.csv",
            mime="text/csv"
        )

        # ==================================
        # 4. DOWNLOAD EXCEL
        # ==================================

        st.divider()

        st.subheader("4. Download Excel")

        excel_file = export_excel(cleaned_df)

        st.download_button(
            label="Download Cleaned Excel",
            data=excel_file,
            file_name="AutoData_AI_Cleaned.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )

        # ==================================
        # 5. CLEANING SUMMARY
        # ==================================

        st.divider()

        st.subheader("5. Cleaning Summary")

        summary = generate_cleaning_summary(
            original_df,
            cleaned_df
        )

        st.dataframe(
            summary,
            use_container_width=True
        )

        summary_file = export_cleaning_summary(summary)

        st.download_button(
            label="Download Cleaning Summary",
            data=summary_file,
            file_name="AutoData_AI_Cleaning_Summary.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )

        # ==================================
        # 6. COMPLETE ANALYSIS REPORT
        # ==================================

        st.divider()

        st.subheader("6. Statistical & Correlation Report")

        profile = generate_dataset_profile(cleaned_df)

        statistics = generate_statistical_report(cleaned_df)

        correlation = generate_correlation_report(cleaned_df)

        report_file = export_analysis_report(
            profile,
            statistics,
            correlation
        )

        st.download_button(
            label="Download Complete Analysis Report",
            data=report_file,
            file_name="AutoData_AI_Analysis_Report.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )

        st.success(
            "All available export files have been generated!"
        )

