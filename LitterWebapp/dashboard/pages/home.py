# Homepage layout of the dashboard -an overview map of the litter observations, with some filters and key statistics. This will be the default page when users navigate to the dashboard.
from dash import html, dcc
import dash_bootstrap_components as dbc
from dashboard.callbacks.home import create_map_figure
from dashboard.objects import dropdowns, buttons
from dashboard.utils import fetch_combined_litter_lookup_data
#from dashboard.callbacks.routing import exit_dashboard

def create_home_page() -> html.Div:
    """
    Creates the advanced, high-impact layout for the home page of the dashboard.
    Maintains all original structural dimensions and exact callback IDs.
    """

    # --- LEEDS BRAND PALETTE & DESIGN TOKENS ---
    LEEDS_BLUE = "#003B70"
    LEEDS_DARK = "#0F172A"
    LEEDS_MUTED = "#64748B"
    LEEDS_BG = "#F8FAFC"
    LEEDS_BORDER = "#E2E8F0"
    LEEDS_CARD_BG = "#FFFFFF"

    # --- ADVANCED INLINE STYLES ---
    # Ambient shadow for a floating, app-like feel with smooth scaling on hover
    glass_dock_style = {
        "backgroundColor": "rgba(255, 255, 255, 0.9)",
        "backdropFilter": "blur(12px)",
        "borderRadius": "16px",
        "border": f"1px solid rgba(226, 232, 240, 0.8)",
        "boxShadow": "0 10px 40px -10px rgba(15, 23, 42, 0.08)",
        "padding": "12px 24px",
        "position": "relative",
        "zIndex": 1050
    }

    primary_card_style = {
        "backgroundColor": LEEDS_CARD_BG,
        "borderRadius": "20px",
        "border": "none",
        "boxShadow": "0 20px 40px -8px rgba(15, 23, 42, 0.05), 0 1px 3px rgba(15, 23, 42, 0.02)",
        "transition": "transform 0.4s cubic-bezier(0.16, 1, 0.3, 1), box-shadow 0.4s cubic-bezier(0.16, 1, 0.3, 1)",
        "overflow": "hidden",
        "cursor": "default"
    }

    # KPI Stat Module Style (Subtle backgrounds with strong left-accent borders)
    kpi_card_style = {
        "backgroundColor": "#F8FAFD",
        "borderRadius": "12px",
        "border": "1px solid #EEF2F6",
        "borderLeft": f"4px solid {LEEDS_BLUE}",
        "padding": "18px",
        "height": "100%",
        "transition": "all 0.3s cubic-bezier(0.25, 0.8, 0.25, 1)",
        "boxShadow": "0 2px 8px -2px rgba(0, 59, 112, 0.03)"
    }

    dropdown_style = {
        "width": "100%",
        "fontFamily": "inherit",
        "fontSize": "0.9rem",
        "border": "none"
    }

    stat_label_style = {
        "fontSize": "0.7rem",
        "fontWeight": "700",
        "letterSpacing": "0.08em",
        "textTransform": "uppercase",
        "color": LEEDS_MUTED,
        "marginBottom": "8px",
        "display": "block"
    }

    layout = html.Div([

        # --- TOP CONTROL DOCK ---
        # Acts as a floating 'island' for filters rather than standard columns
        html.Div([
            dbc.Row([
                # Filters
                dbc.Col([
                    dcc.Dropdown(
                        placeholder="Filter by Litter Type",
                        options=dropdowns.litter_type_dropdown,
                        id="home-filter-litter-type-dropdown",
                        clearable=False,
                        style=dropdown_style,
                        className="custom-dropdown shadow-none"
                    )
                ], width=3, className="border-end px-3"),
                
                dbc.Col([
                    dcc.Dropdown(
                        placeholder="Filter by Quantity",
                        options=dropdowns.quantity_dropdown,
                        id="home-filter-quantity-dropdown",
                        clearable=False,
                        style=dropdown_style,
                        className="custom-dropdown shadow-none"
                    )
                ], width=3, className="border-end px-3"),
                
                dbc.Col([
                    dcc.Dropdown(
                        placeholder="Filter by Source",
                        options=dropdowns.source_dropdown,
                        id="home-filter-source-dropdown",
                        clearable=False,
                        style=dropdown_style,
                        className="custom-dropdown shadow-none"
                    )
                ], width=3, className="px-3"),

                # Exit Button
                dbc.Col([
                    html.Div(buttons.exit_dashboard_button, className="btn-interactive hover-lift w-100 d-flex justify-content-end")
                ], width=3, className="d-flex align-items-center ps-4")
                
            ], className="align-items-center g-0")
        ], style=glass_dock_style, className="mb-4 mx-auto"),

        # --- MAIN WORKSPACE ---
        dbc.Row([
            # Left side: Immersive Map Viewport
            dbc.Col([
                dbc.Card([
                    dbc.CardBody([
                        html.Div(id="home-map-container", className="h-100 p-0 m-0", children=[
                            dcc.Loading(
                                id="loading-home-map",
                                type="dot", # Changed to 'dot' for a more modern loading aesthetic
                                color=LEEDS_BLUE,
                                children=dcc.Graph(
                                    id="home-map",
                                    figure={},
                                    config={"displayModeBar": "hover", "scrollZoom": True},
                                    # Pushed border radius higher to match outer card, removed default borders
                                    style={"height": "76vh", "borderRadius": "18px"}  
                                )
                            )
                        ])
                    ], className="p-2") # Tight padding wraps the map closely to the card edge
                ], className="h-100 card-hover-effect", style=primary_card_style)
            ], width=8),
            
            # Right side: Analytical Insights Panel
            dbc.Col([
                dbc.Card([
                    dbc.CardBody([
                        
                        html.Div([
                            html.H4("Primary Insights", className="mb-4 text-dark fw-bold", style={"fontSize": "1.25rem", "letterSpacing": "-0.02em"}),
                            
                            html.Div(id="home-statistics-container", children=[
                                
                                # KPI Grid Layout (2x2 asymmetric)
                                dbc.Row([
                                    # Top Row: Numeric KPIs (Half width)
                                    dbc.Col([
                                        html.Div([
                                            html.Span("Total Count", style=stat_label_style),
                                            html.Div(id="stat-total-observations", children="Total Observations: 0", className="fw-bolder fs-4", style={"color": LEEDS_BLUE, "lineHeight": "1.2"})
                                        ], style=kpi_card_style, className="kpi-hover")
                                    ], width=6, className="mb-3 pe-2"),
                                    
                                    dbc.Col([
                                        html.Div([
                                            html.Span("Avg. Quantity", style=stat_label_style),
                                            html.Div(id="stat-average-quantity", children="Average Quantity: 0", className="fw-bolder fs-4", style={"color": LEEDS_DARK, "lineHeight": "1.2"})
                                        ], style=kpi_card_style, className="kpi-hover")
                                    ], width=6, className="mb-3 ps-2"),
                                ]),

                                dbc.Row([
                                    # Bottom Row: Categorical KPIs (Full width for longer text)
                                    dbc.Col([
                                        html.Div([
                                            html.Span("Dominant Litter Category", style=stat_label_style),
                                            html.Div(id="stat-most-common-category", children="Most Common Category: N/A", className="fw-bold fs-5", style={"color": LEEDS_DARK})
                                        ], style={**kpi_card_style, "borderLeft": f"4px solid {LEEDS_MUTED}"}, className="kpi-hover mb-3")
                                    ], width=12),
                                    
                                    dbc.Col([
                                        html.Div([
                                            html.Span("Primary Suspected Source", style=stat_label_style),
                                            html.Div(id="stat-most-common-source", children="Most Common Source: N/A", className="fw-bold fs-5", style={"color": LEEDS_DARK})
                                        ], style={**kpi_card_style, "borderLeft": f"4px solid {LEEDS_DARK}"}, className="kpi-hover mb-3")
                                    ], width=12),
                                ])
                            ]),
                        ], className="flex-grow-1"),
                        
                        # Download Action Bar (Pinned bottom)
                        html.Div(id="home-download-container", children=[
                            html.Hr(style={"color": LEEDS_BORDER, "margin": "20px 0"}),
                            dbc.Button(
                                "Export Dataset (CSV)", 
                                id="download-csv-button", 
                                color="dark", # Using dark mode button for higher contrast/premium feel
                                className="w-100 fw-bold py-3 shadow-sm btn-interactive border-0", 
                                style={
                                    "borderRadius": "12px", 
                                    "letterSpacing": "0.03em", 
                                    "fontSize": "0.9rem",
                                    "textTransform": "uppercase",
                                    "backgroundColor": LEEDS_DARK
                                }
                            ),
                            dcc.Download(id="download-csv")
                        ], className="mt-auto") 
                        
                    ], className="d-flex flex-column h-100 p-4")
                ], className="h-100 card-hover-effect", style=primary_card_style)
            ], width=4)
        ], style={"height": "80vh"}) 
        
    ], style={"height": "100vh", "padding": "24px 32px", "backgroundColor": LEEDS_BG, "overflow": "hidden", "fontFamily": "-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif"})

    return layout