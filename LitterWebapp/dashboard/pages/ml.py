# ML Page, with a map the user can interact with to see model predictions for the area, present a word cloud of the area, and a dbscan for the litter
from dash import html, dcc
import dash_bootstrap_components as dbc
from dashboard.objects import dropdowns, buttons
from dashboard.utils import create_empty_figure
from dashboard.callbacks.ml import update_ml_map, update_ml_wordcloud


def create_ml_page() -> html.Div:
    """
    Creates the Machine Learning analytics view layout with modular cards and balanced viewports.
    Maintains all original component logic and exact callback IDs.
    """

    # Leeds Brand Palette Variables
    LEEDS_BLUE = "#003B70"
    LEEDS_DARK = "#0F172A"
    LEEDS_MUTED = "#64748B"
    LEEDS_BG = "#F8FAFC"
    LEEDS_BORDER = "#E2E8F0"
    LEEDS_CARD_BG = "#FFFFFF"

    # Refined Card Style (Layered shadows & smooth cubic-bezier transitions)
    hover_card_style = {
        "borderRadius": "14px",
        "border": f"1px solid {LEEDS_BORDER}",
        "boxShadow": "0 4px 12px -2px rgba(15, 23, 42, 0.04), 0 2px 6px -1px rgba(15, 23, 42, 0.02)",
        "transition": "transform 0.25s cubic-bezier(0.16, 1, 0.3, 1), box-shadow 0.25s cubic-bezier(0.16, 1, 0.3, 1), border-color 0.25s ease",
        "cursor": "default",
        "backgroundColor": LEEDS_CARD_BG,
    }

    dropdown_style = {
        "width": "100%",
        "fontFamily": "inherit",
        "fontSize": "0.85rem",
    }

    section_header_style = {
        "fontSize": "0.72rem",
        "fontWeight": "700",
        "letterSpacing": "0.08em",
        "textTransform": "uppercase",
        "color": LEEDS_MUTED,
        "marginBottom": "0.75rem",
    }

    metric_block_style = {
        "backgroundColor": "#FAFBFD",
        "border": f"1px solid {LEEDS_BORDER}",
        "borderRadius": "10px",
        "padding": "12px 16px",
    }

    layout = html.Div([
        # Top Control Bar Row
        dbc.Row([
            dbc.Col([
                html.Div([
                    dcc.Dropdown(
                        placeholder="Filter by Litter Type",
                        options=dropdowns.litter_type_dropdown,
                        id="ml-filter-litter-type-dropdown",
                        clearable=False,
                        style=dropdown_style,
                        className="custom-dropdown shadow-sm"
                    )
                ], className="w-100")
            ], width=4, className="d-flex align-items-center"),

            dbc.Col([
                html.Div([
                    dcc.Dropdown(
                        placeholder="Filter by Toxicity",
                        options=dropdowns.toxicity_dropdown,
                        id="ml-filter-toxicity-dropdown",
                        clearable=False,
                        style=dropdown_style,
                        className="custom-dropdown shadow-sm"
                    )
                ], className="w-100")
            ], width=4, className="d-flex align-items-center"),

            dbc.Col([
                html.Div([
                    dcc.Dropdown(
                        placeholder="Filter by Time Period",
                        options=dropdowns.time_period_dropdown,
                        id="ml-filter-time-period-dropdown",
                        clearable=False,
                        style=dropdown_style,
                        className="custom-dropdown shadow-sm"
                    )
                ], className="w-100")
            ], width=4, className="d-flex align-items-center"),
        ], className="mb-3", style={"height": "5vh"}),

        # Main Workspace Row for Map and Intelligence Side Panel
        dbc.Row([
            # Left side: Spatial Prediction Map (Width 8)
            dbc.Col([
                dbc.Card([
                    dbc.CardBody([
                        html.Div("Spatial Prediction Model", style=section_header_style),
                        html.Div(id="ml-map-container", className="d-flex flex-column h-100", children=[
                            dcc.Loading(
                                id="loading-ml-map",
                                type="circle",
                                color=LEEDS_BLUE,
                                children=dcc.Graph(
                                    id="ml-map",
                                    figure=create_empty_figure(),
                                    config={"displayModeBar": "hover", "scrollZoom": True},
                                    style={"height": "76vh", "borderRadius": "10px", "overflow": "hidden"}  
                                )
                            )
                        ])
                    ], className="p-3 d-flex flex-column h-100") 
                ], className="h-100 card-hover-effect", style=hover_card_style)
            ], width=8),
            
            # Right side: Urgency Score & Word Cloud Analysis (Width 4)
            dbc.Col([
                # Urgency Card Module
                dbc.Card([
                    dbc.CardBody([
                        html.Div("Litter Cleanup Urgency", style=section_header_style),
                        
                        html.Div([
                            # Urgency Score Block
                            html.Div([
                                html.Span("Urgency Score", style={"fontSize": "0.68rem", "fontWeight": "700", "letterSpacing": "0.06em", "textTransform": "uppercase", "color": LEEDS_MUTED, "display": "block", "marginBottom": "4px"}),
                                html.Div(
                                    id="ml-urgency-score", 
                                    children="Urgency Score: 0", 
                                    className="fw-bold transition-value",
                                    style={"color": LEEDS_BLUE, "fontSize": "1.1rem"}
                                )
                            ], style=metric_block_style, className="mb-2"),

                            # Urgency Description Block
                            html.Div([
                                html.Span("Urgency Description", style={"fontSize": "0.68rem", "fontWeight": "700", "letterSpacing": "0.06em", "textTransform": "uppercase", "color": LEEDS_MUTED, "display": "block", "marginBottom": "4px"}),
                                html.Div(
                                    id="ml-urgency-description", 
                                    children="Urgency Description: N/A", 
                                    className="fw-semibold transition-value",
                                    style={"color": LEEDS_DARK, "fontSize": "0.9rem"}
                                )
                            ], style=metric_block_style)
                        ])
                    ], className="p-3")
                ], className="card-hover-effect mb-3", style=hover_card_style),

                # Word Cloud Analysis Card Module
                dbc.Card([
                    dbc.CardBody([
                        html.Div("Textual Frequency & Keywords", style=section_header_style),
                        html.Div(id="ml-word-cloud-container", children=[
                            dcc.Loading(
                                id="loading-ml-word-cloud",
                                type="circle",
                                color=LEEDS_BLUE,
                                children=dcc.Graph(
                                    id="ml-word-cloud",
                                    figure=create_empty_figure(),
                                    config={"displayModeBar": False},
                                    style={"height": "36vh", "borderRadius": "8px"}
                                )
                            )
                        ])
                    ], className="p-3 d-flex flex-column h-100")
                ], className="card-hover-effect", style={**hover_card_style, "height": "calc(83vh - 220px)"})
            ], width=4)
        ], style={"height": "83vh"})
    ], style={
        "height": "100vh", 
        "padding": "24px", 
        "backgroundColor": LEEDS_BG, 
        "overflow": "hidden",
        "fontFamily": "-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif"
    })

    return layout


        