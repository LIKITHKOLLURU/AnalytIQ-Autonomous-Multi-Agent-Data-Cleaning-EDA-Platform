
import plotly.express as px
import pandas as pd

from tools.visualization import export_chart_as_image


# Sample dataset
data = {
    "Age": [22, 25, 28, 30, 35, 40],
    "Salary": [25000, 30000, 40000, 45000, 55000, 65000]
}

df = pd.DataFrame(data)


# Create a histogram
fig = px.histogram(
    df,
    x="Age",
    title="Age Distribution"
)


# Export chart as PNG
image_path = export_chart_as_image(
    fig,
    "age_distribution.png"
)

print("\nCHART EXPORTED SUCCESSFULLY!")
print("Image Location:", image_path)
