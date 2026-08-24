# Overall Layout of the Dashboard and routing
from dashboard.callbacks.routing import display_page  # This will register the routing callback to update the page content based on the URL path, allowing for navigation between different pages of the dashboard without needing to reload the entire page.
from dashboard.dash_app import dashapp
from dash import html, dcc
import dash_bootstrap_components as dbc

server = dashapp.server


dashapp.layout = dbc.Container(
    children=[
        # Tracks URL path for page routing; refresh=True handles redirection out to FastAPI
        dcc.Location(id="page-url", refresh=True),  
        
        dbc.Row([
            # Side navigation bar (2/12 width)
            dbc.Col([
                html.Div([
                    # Dashboard Branding Header
                    html.Div([
                        html.H2("Litter Dashboard", className="text-white fw-bold mb-0 fs-4 tracking-tight"),
                        html.Span("Leeds Insights Engine", className="text-muted fs-7 mt-1 d-block", style={"color": "#9ca3af !important"})
                    ], className="px-3 pt-4 pb-3"),
                    
                    html.Hr(style={"borderColor": "rgba(255,255,255,0.15)", "margin": "0 0 20px 0"}),
                    
                    # Navigation Links with updated spacing and pills framework
                    dbc.Nav(
                        [
                            dbc.NavLink(
                                [html.I(className="bi bi-house-door-fill me-2"), "Home"], 
                                href="/dash/", 
                                active="exact",
                                className="text-white-50 py-2.5 px-3 rounded mb-1"
                            ),
                            dbc.NavLink(
                                [html.I(className="bi bi-map-fill me-2"), "Map"], 
                                href="/dash/map", 
                                active="exact",
                                className="text-white-50 py-2.5 px-3 rounded mb-1"
                            ),
                            dbc.NavLink(
                                [html.I(className="bi bi-graph-up-arrow me-2"), "Statistics"], 
                                href="/dash/statistics", 
                                active="exact",
                                className="text-white-50 py-2.5 px-3 rounded mb-1"
                            ),
                            dbc.NavLink(
                                [html.I(className="bi bi-graph-up-arrow me-2"), "Machine Learning"], 
                                href="/dash/ml", 
                                active="exact",
                                className="text-white-50 py-2.5 px-3 rounded mb-1"
                            ),
                        ],
                        vertical=True,
                        pills=True,
                        className="px-2"
                    ),
                ], className="h-100 d-flex flex-column")
            ], 
            width=2, 
            # Custom dark styling context applied directly to side navigation container column
            style={
                "backgroundColor": "#1e293b", 
                "height": "100vh", 
                "boxShadow": "4px 0 10px rgba(0,0,0,0.05)",
                "zIndex": "10"
            }),
            
            # Main content of the page (10/12 width)
            dbc.Col([
                html.Div(
                    id="page-content", 
                    style={
                        "height": "100vh", 
                        "backgroundColor": "#f4f6f8", 
                        "overflowY": "auto"
                    }
                )
            ], width=10, style={"padding": "0"})
        ], className="g-0") 
    ],
    fluid=True,
    style={"height": "100vh", "padding": "0", "overflow": "hidden"}
)

# Run the app
if __name__ == "__main__":
    dashapp.run_server(debug=True)