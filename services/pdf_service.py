
import os
import pandas as pd

from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch

from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    HRFlowable,
    Image,
    PageBreak
)



# --------------------------------------------------
# 1. Convert values into readable PDF text
# --------------------------------------------------

def format_value(value):

    if value is None:
        return "N/A"

    if isinstance(value, pd.DataFrame):
        return value.to_string(index=False)

    if isinstance(value, dict):
        return ", ".join(
            f"{key}: {format_value(val)}"
            for key, val in value.items()
        )

    if isinstance(value, (list, tuple)):
        return ", ".join(str(item) for item in value)

    return str(value)


# --------------------------------------------------
# 2. Add a section heading
# --------------------------------------------------

def add_heading(story, text, styles):

    story.append(Spacer(1, 12))
    story.append(Paragraph(escape(str(text)), styles["Heading2"]))
    story.append(
        HRFlowable(
            width="100%",
            thickness=0.7,
            color=colors.grey
        )
    )
    story.append(Spacer(1, 8))


# --------------------------------------------------
# 3. Add a key-value table
# --------------------------------------------------

def add_key_value_table(story, data):

    if not isinstance(data, dict) or not data:
        return

    table_data = [["Metric", "Value"]]

    for key, value in data.items():

        if isinstance(value, (dict, pd.DataFrame)):
            value = format_value(value)

        table_data.append([
            str(key),
            str(value)
        ])

    table = Table(
        table_data,
        colWidths=[2 * inch, 4.5 * inch],
        repeatRows=1
    )

    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#243B55")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6)
    ]))

    story.append(table)
    story.append(Spacer(1, 10))


# --------------------------------------------------
# 4. Add a Pandas DataFrame as a PDF table
# --------------------------------------------------

def add_dataframe_table(story, dataframe):

    if not isinstance(dataframe, pd.DataFrame):
        return

    if dataframe.empty:
        story.append(Paragraph("No data available.", getSampleStyleSheet()["BodyText"]))
        return

    # Limit displayed rows to keep the PDF readable
    display_df = dataframe.head(15).copy()

    table_data = [
        [str(column) for column in display_df.columns]
    ]

    for row in display_df.itertuples(index=False, name=None):
        table_data.append([
            str(value) if pd.notna(value) else "N/A"
            for value in row
        ])

    table = Table(
        table_data,
        repeatRows=1,
        hAlign="LEFT"
    )

    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#243B55")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 7),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5)
    ]))

    story.append(table)

    if len(dataframe) > 15:
        story.append(Paragraph(
            f"Showing 15 of {len(dataframe)} rows.",
            getSampleStyleSheet()["Italic"]
        ))

    story.append(Spacer(1, 10))


# --------------------------------------------------
# 5. Generate the complete PDF report
# --------------------------------------------------

def generate_pdf_report(report_result, output_path):

    # Support both the direct report dictionary and
    # the complete Report Agent result.
    if "report" in report_result:
        report = report_result["report"]
    else:
        report = report_result

    os.makedirs(
        os.path.dirname(output_path) or ".",
        exist_ok=True
    )

    document = SimpleDocTemplate(
        output_path,
        pagesize=A4,
        rightMargin=40,
        leftMargin=40,
        topMargin=45,
        bottomMargin=45
    )

    styles = getSampleStyleSheet()

    styles.add(ParagraphStyle(
        name="ReportTitle",
        parent=styles["Title"],
        fontSize=20,
        alignment=TA_CENTER,
        textColor=colors.HexColor("#243B55"),
        spaceAfter=15
    ))

    story = []

    # Report title
    story.append(Paragraph(
        escape(str(report.get(
            "report_title",
            "AutoData AI - Dataset Analysis Report"
        ))),
        styles["ReportTitle"]
    ))

    story.append(Paragraph(
        "Generated at: " + escape(str(
            report.get("generated_at", "N/A")
        )),
        styles["Normal"]
    ))

    story.append(Spacer(1, 20))

    # Dataset information
    add_heading(story, "1. Dataset Overview", styles)

    add_key_value_table(
        story,
        report.get("dataset_information", {})
    )

    # Cleaning information
    add_heading(story, "2. Data Cleaning Summary", styles)

    cleaning = report.get("cleaning_information", {})

    for section_name in ["cleaning_log", "outlier_log"]:

        story.append(Paragraph(
            escape(section_name.replace("_", " ").title()),
            styles["Heading3"]
        ))

        value = cleaning.get(section_name)

        if isinstance(value, pd.DataFrame):
            add_dataframe_table(story, value)

        elif value is not None:
            story.append(Paragraph(
                escape(format_value(value)),
                styles["BodyText"]
            ))

    add_key_value_table(story, {
        "Duplicate Rows": cleaning.get("duplicate_count", 0)
    })

    # EDA information
    add_heading(story, "3. Exploratory Data Analysis", styles)

    eda = report.get("eda_information", {})
    statistics = eda.get("statistics", {})

    for section_name in [
        "descriptive",
        "central_tendency",
        "dispersion",
        "distribution",
        "categorical"
    ]:

        value = statistics.get(section_name)

        if value is not None:

            story.append(Paragraph(
                escape(section_name.replace("_", " ").title()),
                styles["Heading3"]
            ))

            add_dataframe_table(story, value)

    # Correlation information
    add_heading(story, "4. Correlation Analysis", styles)

    correlations = eda.get("correlations", {})

    for method in ["pearson", "spearman", "kendall"]:

        matrix = correlations.get(method)

        if isinstance(matrix, pd.DataFrame):

            story.append(Paragraph(
                escape(method.title() + " Correlation"),
                styles["Heading3"]
            ))

            add_dataframe_table(story, matrix.reset_index())

    strong_correlations = correlations.get("strong_correlations")

    if isinstance(strong_correlations, pd.DataFrame):

        story.append(Paragraph(
            "Strong Correlations",
            styles["Heading3"]
        ))

        add_dataframe_table(story, strong_correlations)

    # Visualization summary
   # Visualization summary
    add_heading(story, "5. Visualization Summary", styles)

    visualization = report.get(
        "visualization_information", {}
    )

    add_key_value_table(story, visualization)

    # Insert chart images
    # chart_paths = report_result.get("chart_paths", {})
    visualization_result = report_result.get(
    "visualization_result", {}
)

    chart_paths = visualization_result.get(
    "chart_paths", {}
    )

    add_chart_images(
        story,
        chart_paths,
        styles
    )

    # AI executive summary
    add_heading(story, "6. AI Executive Summary", styles)

    ai_summary = report.get("AI_Executive_Summary", "")

    if ai_summary:

        for line in str(ai_summary).splitlines():

            line = line.strip()

            if not line:
                story.append(Spacer(1, 5))

            elif line.startswith("#"):
                heading_text = line.lstrip("#").strip()
                story.append(Paragraph(
                    escape(heading_text),
                    styles["Heading3"]
                ))

            else:
                story.append(Paragraph(
                    escape(line),
                    styles["BodyText"]
                ))
                story.append(Spacer(1, 4))

    else:
        story.append(Paragraph(
            "AI summary is not available.",
            styles["BodyText"]
        ))

    # Footer and page number
    def add_page_number(canvas, doc):

        canvas.saveState()

        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(colors.grey)

        canvas.drawCentredString(
            A4[0] / 2,
            25,
            f"AutoData AI | Page {doc.page}"
        )

        canvas.restoreState()

    # Build PDF
    document.build(
        story,
        onFirstPage=add_page_number,
        onLaterPages=add_page_number
    )

    return output_path



import os


def add_chart_images(story, chart_paths, styles):

    """
    Add generated chart images to the PDF report.
    """

    if not chart_paths:
        story.append(
            Paragraph(
                "No visualization images available.",
                styles["BodyText"]
            )
        )
        return

    for chart_name, image_path in chart_paths.items():

        if not os.path.exists(image_path):
            continue

        story.append(
            Paragraph(
                str(chart_name),
                styles["Heading3"]
            )
        )

        chart = Image(
            image_path,
            width=6.2 * inch,
            height=3.6 * inch
        )

        chart.hAlign = "CENTER"

        story.append(chart)
        story.append(Spacer(1, 15))

