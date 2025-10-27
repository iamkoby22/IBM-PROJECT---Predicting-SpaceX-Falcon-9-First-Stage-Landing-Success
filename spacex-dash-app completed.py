# Import required libraries
import pandas as pd
import dash
from dash import html, dcc
from dash.dependencies import Input, Output
import plotly.express as px

# Read the SpaceX data into pandas dataframe
spacex_df = pd.read_csv("spacex_launch_dash.csv")
max_payload = spacex_df["Payload Mass (kg)"].max()
min_payload = spacex_df["Payload Mass (kg)"].min()

# Create a dash application
app = dash.Dash(__name__)

# Build dropdown options (include the "All Sites" option)
site_options = [{"label": "All Sites", "value": "ALL"}]
site_options += [{"label": s, "value": s} for s in sorted(spacex_df["Launch Site"].unique())]

# Create an app layout
app.layout = html.Div(
    children=[
        html.H1(
            "SpaceX Launch Records Dashboard",
            style={"textAlign": "center", "color": "#503D36", "fontSize": 40},
        ),
        # TASK 1: Launch Site dropdown
        dcc.Dropdown(
            id="site-dropdown",
            options=site_options,
            value="ALL",
            placeholder="Select a Launch Site here",
            searchable=True,
            style={"width": "80%", "margin": "0 auto"},
        ),
        html.Br(),

        # TASK 2: Pie chart
        html.Div(dcc.Graph(id="success-pie-chart")),
        html.Br(),

        html.P("Payload range (Kg):", style={"textAlign": "center"}),
        # TASK 3: Range slider
        dcc.RangeSlider(
            id="payload-slider",
            min=0,
            max=10000,
            step=1000,
            value=[min_payload, max_payload],
            marks={0: "0", 2500: "2.5k", 5000: "5k", 7500: "7.5k", 10000: "10k"},
            tooltip={"placement": "bottom", "always_visible": False},
        ),

        html.Br(),
        # TASK 4: Scatter plot
        html.Div(dcc.Graph(id="success-payload-scatter-chart")),
    ]
)

# TASK 2: Pie chart callback
@app.callback(
    Output(component_id="success-pie-chart", component_property="figure"),
    Input(component_id="site-dropdown", component_property="value"),
)
def get_pie_chart(entered_site):
    if entered_site == "ALL":
        # For ALL sites: show total success count per site (sum of class)
        df_group = (
            spacex_df.groupby("Launch Site", as_index=False)["class"].sum()
            .rename(columns={"class": "Successes"})
        )
        fig = px.pie(
            df_group,
            values="Successes",
            names="Launch Site",
            title="Total Successful Launches by Site",
        )
    else:
        # For a specific site: show success vs. failure counts
        df_site = spacex_df[spacex_df["Launch Site"] == entered_site]
        df_counts = (
            df_site["class"]
            .value_counts()
            .rename_axis("Outcome")
            .reset_index(name="Count")
        )
        df_counts["Outcome"] = df_counts["Outcome"].map({1: "Success", 0: "Failure"})
        fig = px.pie(
            df_counts,
            values="Count",
            names="Outcome",
            title=f"Launch Outcomes for {entered_site}",
        )
    return fig

# TASK 4: Scatter plot callback
@app.callback(
    Output(component_id="success-payload-scatter-chart", component_property="figure"),
    [
        Input(component_id="site-dropdown", component_property="value"),
        Input(component_id="payload-slider", component_property="value"),
    ],
)
def update_scatter(entered_site, payload_range):
    low, high = payload_range
    df_filtered = spacex_df[
        (spacex_df["Payload Mass (kg)"] >= low)
        & (spacex_df["Payload Mass (kg)"] <= high)
    ]

    if entered_site != "ALL":
        df_filtered = df_filtered[df_filtered["Launch Site"] == entered_site]
        title = f"Payload vs. Outcome for {entered_site}"
    else:
        title = "Payload vs. Outcome for All Sites"

    fig = px.scatter(
        df_filtered,
        x="Payload Mass (kg)",
        y="class",
        color="Booster Version Category",
        hover_data=["Launch Site", "Booster Version"],
        title=title,
    )
    # Improve y-axis ticks (0 = Failure, 1 = Success)
    fig.update_yaxes(
        tickmode="array",
        tickvals=[0, 1],
        ticktext=["Failure (0)", "Success (1)"],
        rangemode="tozero",
    )
    return fig


# Run the app
if __name__ == "__main__":
    app.run(debug=False, host="0.0.0.0", port=8051)

