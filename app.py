import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
import dash
from dash import dcc, html
from dash.dependencies import Input, Output

external_stylesheets = [
    {
        'href': 'https://stackpath.bootstrapcdn.com/bootstrap/4.1.3/css/bootstrap.min.css',
        'rel': 'stylesheet',
        'integrity': 'sha384-MCw98/SFnGE8fJT3GXwEOngsV7Zt27NXFoaoApmYm81iuXoPkFOJwJ8ERdknLPMO',
        'crossorigin': 'anonymous'
    }
]

patient = pd.read_csv("IndividualDetails.csv")
total = patient.shape[0]
active = patient[patient["current_status"] == "Hospitalized"].shape[0]
recovered = patient[patient["current_status"] == "Recovered"].shape[0]
death = patient[patient["current_status"] == "Deceased"].shape[0]

options = [
    {"label": "ALL", "value": "ALL"},
    {"label": "Hospitalized", "value": "Hospitalized"},
    {"label": "Recovered", "value": "Recovered"},
    {"label": "Deceased", "value": "Deceased"}
]

details = pd.read_csv("AgeGroupDetails.csv")

# ---- NEW: daily cases for the line graph ----
# CHANGE THIS: put your own date column name if it is not diagnosed_date
DATE_COL = "diagnosed_date"
patient[DATE_COL] = pd.to_datetime(patient[DATE_COL], dayfirst=True, errors="coerce")
daily = (
    patient.dropna(subset=[DATE_COL])
    .groupby(DATE_COL)
    .size()
    .reset_index(name="cases")
    .sort_values(DATE_COL)
)
# 7 day average makes the waves easier to see
daily["avg7"] = daily["cases"].rolling(7).mean()

line_fig = go.Figure()
line_fig.add_trace(go.Scatter(x=daily[DATE_COL], y=daily["cases"],
                              mode="lines", name="Daily cases", opacity=0.4))
line_fig.add_trace(go.Scatter(x=daily[DATE_COL], y=daily["avg7"],
                              mode="lines", name="7 day average"))
line_fig.update_layout(title="Daily new cases over time",
                       xaxis_title="Date", yaxis_title="Cases")
# ---------------------------------------------

app = dash.Dash(__name__, external_stylesheets=external_stylesheets)
server=app.server

app.layout = html.Div([
    html.H1("corona Virus Pandemic",
            style={"color": "blue", "textAlign": "center", "margin-top": 20, "marginBottom": 50}),

    html.Div([
        html.Div([
            html.Div([
                html.Div([
                    html.H3("total cases", className="card-light"),
                    html.H4(total, className="card-light"),
                ], className="card-body")
            ], className="card bg-danger")
        ], className="col-md-3"),
        html.Div([
            html.Div([
                html.Div([
                    html.H3("active cases", className="card-light"),
                    html.H4(active, className="card-light"),
                ], className="card-body")
            ], className="card bg-info")
        ], className="col-md-3"),
        html.Div([
            html.Div([
                html.Div([
                    html.H3("Recovered", className="card-light"),
                    html.H4(recovered, className="card-light"),
                ], className="card-body")
            ], className="card bg-warning")
        ], className="col-md-3"),
        html.Div([
            html.Div([
                html.Div([
                    html.H3("Deaths", className="card-light"),
                    html.H4(death, className="card-light"),
                ], className="card-body")
            ], className="card bg-success")
        ], className="col-md-3"),
    ], className='row', style={"margin-top": 20, "marginBottom": 50}),

    html.Div([
        html.Div([
            dcc.Graph(id="Pie",
                      figure={"data": [go.Pie(labels=details["AgeGroup"], values=details["TotalCases"])],
                              "layout": go.Layout(title="Age Group comaparison with cases")}),
        ], className="col-md-6"),

        # NEW: line graph goes in the empty column
        html.Div([
            dcc.Graph(id="line", figure=line_fig),
        ], className="col-md-6"),
    ], className='row'),

    html.Div([
        html.Div([
            html.Div([
                html.Div([
                    dcc.Dropdown(id="picker", options=options, value="ALL", style={'color': '#1e293b'}),
                    dcc.Graph(id="bar")
                ], className="card-body")
            ], className="card")
        ], className='col-md-12'),
    ], className='row', style={"margin-top": 20, "marginBottom": 50}),
], className='container')


@app.callback(Output("bar", "figure"), Input("picker", "value"))
def update_graph(type):
    if type == "ALL":
        pbar = patient["detected_state"].value_counts().reset_index()
        pbar.columns = ["state", "count"]
        return {"data": [go.Bar(x=pbar["state"], y=pbar["count"])],
                "layout": go.Layout(title="state total count")}
    else:
        npat = patient[patient["current_status"] == type]
        pbar = npat["detected_state"].value_counts().reset_index()
        pbar.columns = ["state", "count"]
        return {"data": [go.Bar(x=pbar["state"], y=pbar["count"])],
                "layout": go.Layout(title="state total count")}


if __name__ == '__main__':
    app.run(debug=True)
