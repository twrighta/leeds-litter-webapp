# Dashboard universal buttons

from dash import html, dcc
import dash_bootstrap_components as dbc


exit_dashboard_button = dbc.Button(
    id="exit-dashboard-btn",
    children=[
        html.I(className="bi bi-box-arrow-right me-2"), 
        "Exit Dashboard"
    ],
    color="link", 
    className="text-muted text-decoration-none fw-semibold px-3 py-2",
    style={
        "fontSize": "0.9rem",
        "transition": "color 0.2s ease"
    }
)

ml_radius_button = dbc.Button(
    id="ml-radius-btn",
    children=[
        html.I(className="bi bi-rulers me-2"),
        "Set Radius"
    ],
    color="primary",
    className="fw-semibold"
)
