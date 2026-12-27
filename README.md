# 🤖 AutoData AI
### Autonomous Multi-Agent Data Cleaning & Exploratory Data Analysis Platform

AutoData AI is an intelligent, agent-based data analytics platform designed to automate the complete data analysis lifecycle, from dataset uploading and data quality assessment to preprocessing, exploratory data analysis, visualization, AI-powered insights, report generation, and email delivery.

Built using **Python, Streamlit, LangGraph, and Google's Gemini API**, the platform coordinates multiple specialized AI agents to perform data analysis tasks through an integrated workflow.

The system combines traditional data-processing techniques with Generative AI to make data analysis more efficient, structured, explainable, and accessible.

---

## 📌 Project Overview

Working with raw datasets often involves several time-consuming tasks, including:

- Identifying missing values and duplicate records.
- Detecting and treating outliers.
- Correcting inconsistent data types.
- Performing statistical analysis.
- Understanding relationships between variables.
- Creating meaningful visualizations.
- Preparing analysis reports.

AutoData AI addresses these challenges through an autonomous multi-agent architecture in which each agent is responsible for a specific stage of the data analysis process.

Users can upload CSV or Excel datasets, process the data, obtain analytical insights, generate reports, and distribute the results through email.

---

## 🎯 Project Objectives

1. Automate dataset profiling and data quality assessment.
2. Implement intelligent data cleaning and preprocessing.
3. Perform comprehensive statistical and exploratory data analysis.
4. Generate automated visualizations for numerical and categorical attributes.
5. Integrate multiple specialized AI agents using LangGraph.
6. Use Gemini LLM to generate analytical recommendations and insights.
7. Generate downloadable PDF reports containing analysis results.
8. Store dataset metadata, analysis history, and email records in MongoDB.
9. Automate report and processed-dataset delivery through email.
10. Provide an interactive and user-friendly Streamlit interface.

---

## ✨ Key Features

### 1. Dataset Upload
- Upload CSV and Excel datasets.
- Preview uploaded datasets.
- Display dataset dimensions.
- Identify missing values and duplicate records.
- Support structured dataset analysis.

### 2. Automated Data Profiling
- Dataset overview and memory usage.
- Column-level information.
- Numerical and categorical column identification.
- Missing-value analysis.
- Duplicate-record analysis.
- Descriptive dataset summaries.

### 3. Data Cleaning and Preprocessing
- Missing-value detection and handling.
- Mean, median, mode, constant, forward-fill, and backward-fill strategies.
- Duplicate detection and removal.
- IQR-based outlier detection.
- Z-score-based outlier detection.
- Outlier capping and removal.
- Cleaning logs and before-and-after comparisons.

### 4. Data Type Detection and Correction
- Automatic identification of current data types.
- Detection of potential numerical columns.
- Detection of potential date columns.
- Conversion into integer, float, string, category, date, and Boolean types.

### 5. Statistical Analysis
- Descriptive statistics.
- Mean, median, and mode.
- Variance and standard deviation.
- Minimum, maximum, and range.
- Skewness and kurtosis.
- Categorical statistical summaries.

### 6. Univariate and Bivariate Analysis

**Univariate Analysis**
- Numerical distribution analysis.
- Categorical frequency analysis.
- Histogram and distribution visualization.

**Bivariate Analysis**
- Numerical vs. numerical analysis.
- Categorical vs. numerical analysis.
- Categorical vs. categorical analysis.
- Scatter plots and grouped statistical summaries.

### 7. Correlation Analysis
- Pearson correlation.
- Spearman correlation.
- Kendall correlation.
- Correlation heatmaps.
- Identification of strongly correlated variables.

### 8. Automated Data Visualization
- Numerical distribution charts.
- Histograms and box plots.
- Categorical bar charts and pie charts.
- Scatter plots.
- Time-series visualizations.
- Correlation heatmaps.
- Export charts as PNG images using Plotly and Kaleido.

### 9. AI-Powered Multi-Agent Workflow

The platform uses specialized agents coordinated through LangGraph.

| AI Agent | Responsibility |
|---|---|
| Profiler Agent | Analyzes dataset structure and data quality. |
| Cleaning Agent | Performs data cleaning and generates recommendations. |
| EDA Agent | Executes statistical analysis and generates analytical insights. |
| Visualization Agent | Generates and exports appropriate visualizations. |
| Report Agent | Prepares comprehensive reports and AI-generated summaries. |
| Email Agent | Prepares and sends analysis results through SMTP. |

### 10. AI-Generated Reports
- Automated executive summaries.
- Dataset overview.
- Data cleaning information.
- Statistical observations.
- Correlation findings.
- Visualization summaries.
- Potential limitations and recommendations.
- PDF report generation using ReportLab.

### 11. Email Automation
- Gmail SMTP integration.
- Automated email content generation using Gemini.
- Email validation.
- Multiple file attachments.
- Delivery status tracking.
- Email activity logging.

### 12. MongoDB Integration
MongoDB Atlas is used for persistent storage of application information.

The database contains the following collections:

| Collection | Purpose |
|---|---|
| users | User-related information. |
| datasets | Dataset metadata and upload information. |
| cleaning_history | Data cleaning operations and logs. |
| eda_reports | Statistical results and AI-generated reports. |
| email_logs | Email delivery information and status. |

---

## 🏗️ System Architecture

AutoData AI follows a multi-agent architecture in which individual agents perform specialized tasks and a Master Agent coordinates the complete workflow.

```text
                  USER
                    |
                    v
          STREAMLIT APPLICATION
                    |
                    v
             DATASET UPLOAD
                    |
                    v
            MASTER AGENT
                    |
        +-----------+-----------+
        |           |           |
        v           v           v
    PROFILER     CLEANING      EDA
     AGENT        AGENT       AGENT
        |           |           |
        +-----------+-----------+
                    |
                    v
             VISUALIZATION
                 AGENT
                    |
                    v
                REPORT
                 AGENT
                    |
                    v
                 EMAIL
                 AGENT
                    |
          +---------+---------+
          |                   |
          v                   v
       MONGODB             GMAIL SMTP
          |                   |
          v                   v
    STORE HISTORY       SEND RESULTS
          |
          v
      FINAL OUTPUT
```

### Agent Orchestration

**LangGraph** is used to define the workflow, manage shared state, execute agent nodes, and control the sequence of operations.

The Master Agent coordinates:

1. Profiler Agent execution.
2. Cleaning Agent execution.
3. EDA Agent execution.
4. Visualization Agent execution.
5. Report Agent execution.
6. Email Agent execution.
7. MongoDB persistence.

Each agent receives the required information, performs its task, and returns structured results to the overall workflow.

---

## 🛠️ Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python 3.11 |
| Frontend | Streamlit |
| Data Processing | Pandas, NumPy |
| Statistical Analysis | SciPy, Scikit-learn |
| Visualization | Plotly, Matplotlib, Seaborn |
| Agent Framework | LangGraph |
| LLM Integration | Google Gemini API |
| LLM Framework | LangChain |
| Database | MongoDB Atlas |
| Database Driver | PyMongo |
| PDF Generation | ReportLab |
| Excel Processing | OpenPyXL |
| Chart Export | Kaleido |
| Email Service | Gmail SMTP |
| Environment Management | Python-dotenv |
| Development Environment | Visual Studio Code |
| Version Control | Git and GitHub |

---

## 📂 Project Structure

```text
AutoData-AI/
│
├── agents/
│   ├── __init__.py
│   ├── profiler_agent.py
│   ├── cleaning_agent.py
│   ├── eda_agent.py
│   ├── visualization_agent.py
│   ├── report_agent.py
│   ├── email_agent.py
│   └── master_agent.py
│
├── tools/
│   ├── __init__.py
│   ├── data_profiling.py
│   ├── data_cleaning.py
│   ├── data_type_handler.py
│   ├── statistical_analysis.py
│   ├── univariate_bivariate.py
│   ├── correlation_analysis.py
│   ├── visualization.py
│   └── export_utils.py
│
├── services/
│   ├── __init__.py
│   ├── llm_service.py
│   ├── database_service.py
│   ├── persistence_service.py
│   ├── pdf_service.py
│   └── email_service.py
│
├── workflows/
│   └── __init__.py
│
├── reports/
│
├── uploads/
│
├── outputs/
│
├── app.py
├── requirements.txt
├── .env
├── .gitignore
└── README.md
```

---

## ⚙️ Installation and Setup

Follow these instructions to run AutoData AI locally.

### Prerequisites

Install the following:

- Python 3.11 or above.
- Visual Studio Code.
- Git.
- MongoDB Atlas account.
- Google Gemini API key.
- Gmail account with 2-Step Verification enabled.

### Step 1: Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/AutoData-AI.git
```

Navigate into the project directory:

```bash
cd AutoData-AI
```

### Step 2: Create a Virtual Environment

```bash
python -m venv venv
```

Activate the environment.

**Windows PowerShell:**

```powershell
.\venv\Scripts\Activate.ps1
```

**Linux/macOS:**

```bash
source venv/bin/activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Configure Environment Variables

Create a `.env` file in the root directory.

Add the following configuration:

```env
# Google Gemini Configuration
GOOGLE_API_KEY=your_gemini_api_key
GEMINI_MODEL=your_supported_gemini_model

# MongoDB Atlas Configuration
MONGODB_URI=your_mongodb_connection_string

# Gmail SMTP Configuration
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SENDER_EMAIL=your_email@gmail.com
SENDER_APP_PASSWORD=your_gmail_app_password
```

**Important Security Notes:**

- Never upload `.env` to GitHub.
- Never expose API keys, database passwords, or Gmail App Passwords.
- Use Gmail App Passwords rather than your regular Gmail password.
- Configure MongoDB Atlas Network Access securely.
- Keep credentials in environment variables.

### Step 5: Run the Application

Execute:

```bash
streamlit run app.py
```

The application will open in your browser, usually at:

```text
http://localhost:8501
```

---

## 🔄 Application Workflow

The complete intended workflow is:

```text
Upload Dataset
      |
      v
Dataset Profiling
      |
      v
Data Cleaning
      |
      v
Data Type Correction
      |
      v
Statistical Analysis
      |
      v
Exploratory Data Analysis
      |
      v
Correlation Analysis
      |
      v
Automated Visualization
      |
      v
AI Agent Orchestration
      |
      v
AI Insights and Report
      |
      v
PDF Generation
      |
      v
Email Delivery
      |
      v
MongoDB Persistence
      |
      v
Download Results
```

---

## 🧠 AI and LLM Integration

Google Gemini is integrated using LangChain's Google Generative AI package.

The LLM is used for:

- Generating data-cleaning recommendations.
- Interpreting statistical observations.
- Identifying important analytical patterns.
- Generating dataset insights.
- Preparing executive summaries.
- Creating professional email content.

The actual data transformations and statistical calculations are executed using Python-based processing tools. The LLM provides recommendations and explanations rather than replacing deterministic data-processing operations.

---

## 🗄️ Database Design

AutoData AI uses MongoDB Atlas for storing application metadata and analysis history.

**Database Name:**

```text
autodata_ai
```

**Collections:**

```text
autodata_ai
│
├── users
├── datasets
├── cleaning_history
├── eda_reports
└── email_logs
```

The database layer supports:

- Document insertion.
- Document retrieval.
- Document updates.
- Document deletion.
- Persistent analysis records.

Raw uploaded datasets are processed separately; database storage focuses on metadata and analysis records.

---

## 📊 Expected Outputs

After processing a dataset, the platform can generate:

| Output | Format |
|---|---|
| Cleaned Dataset | CSV |
| Cleaned Dataset | Excel |
| Statistical Analysis | Excel |
| Cleaning Summary | Excel |
| Visualization Charts | PNG |
| Complete Analysis Report | PDF |
| AI Executive Summary | Text |
| Email Notification | Email |

---

## 🧪 Testing

The individual components have been tested through separate Python test scripts.

Testing has covered:

- Dataset profiling.
- Missing-value handling.
- Duplicate removal.
- Outlier treatment.
- Statistical analysis.
- Visualization generation.
- Chart export.
- Gemini API integration.
- MongoDB connectivity and CRUD operations.
- PDF report generation.
- Gmail SMTP integration.
- Complete Master Agent execution.

The integrated Master Agent test successfully executed the six-agent workflow, generated 20 email attachments, and saved four documents to MongoDB.

Full Streamlit integration and end-to-end UI testing remain part of the local completion stage.

---

## 🔐 Security Considerations

- API credentials are stored in `.env`.
- `.env` is excluded from Git tracking.
- MongoDB access is controlled through Atlas Network Access.
- Gmail authentication uses an App Password.
- Uploaded datasets should be handled securely.
- Generated files should not be committed to the public repository if they contain private or sensitive data.

---

## 🚀 Future Enhancements

The following improvements can extend the platform:

1. Deploy the application using Streamlit Community Cloud or Docker.
2. Add user authentication and role-based access.
3. Introduce human approval for potentially destructive cleaning operations.
4. Add support for larger datasets and more file formats.
5. Implement advanced anomaly detection.
6. Add automated feature engineering.
7. Integrate predictive machine learning models.
8. Add richer interactive analysis dashboards.
9. Improve database-based analysis history and retrieval.
10. Implement more advanced agent monitoring and error recovery.

---

## ⚠️ Current Development Status

**Project:** AutoData AI – Autonomous Multi-Agent Data Cleaning & EDA Platform

- Core data-processing tools: Implemented.
- Six specialized AI agents: Implemented.
- LangGraph Master Agent: Implemented and independently tested.
- Gemini API integration: Implemented.
- MongoDB persistence: Implemented and tested.
- PDF report generation: Implemented and tested.
- Gmail SMTP integration: Implemented and tested.
- Full Streamlit integration: In progress.
- Local end-to-end testing: Pending.
- Deployment: Planned after local completion.

---

## 👨‍💻 Author

**Likith Kumar**

B.Tech – Computer Science and Engineering  
AI-Driven Language Technologies  
KL University

**Areas of Interest:**
- Artificial Intelligence
- Machine Learning
- Generative AI
- Agentic AI
- Full-Stack Development
- Data Science and Analytics

---

## 📄 License

This project is developed for educational, research, and portfolio purposes.

A formal open-source license can be added when the repository's distribution terms are decided.

---

### ⭐ Support

If you find this project interesting, consider giving the repository a star!

**AutoData AI – Transforming Raw Data into Intelligent Insights.**
