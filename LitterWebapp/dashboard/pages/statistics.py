##################################
# Statistics Page Layout
# Map - 2/3 of width, top half. Left aligned. 
# Time slider - below the map, left aligned.
# Map Line Plot - 1/3 of width, top half. Right aligned.
# Proximity Analysis - Bottom Left - 1/2 width, bottom half.
# Litter Type Analysis (Radar Plot, Histogram, Pie) - Bottom Right - 1/2 width, bottom half.

# Statistics page for the dashboard
from dash import html, dcc
import dash_bootstrap_components as dbc
from dashboard.objects.dropdowns import stats_time_slider_type_dropdown, stats_count_type_dropdown
from dashboard.callbacks.statistics import update_map, modify_time_slider

def create_stats_page() -> html.Div:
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

    button_style = {
        "borderRadius": "8px",
        "fontSize": "0.82rem",
        "padding": "6px 12px",
        "color": LEEDS_BLUE,
        "borderColor": "rgba(0, 59, 112, 0.3)",
        "backgroundColor": "transparent",
        "fontWeight": "600",
        "transition": "all 0.2s cubic-bezier(0.16, 1, 0.3, 1)",
    }

    section_header_style = {
        "fontSize": "0.72rem",
        "fontWeight": "700",
        "letterSpacing": "0.08em",
        "textTransform": "uppercase",
        "color": LEEDS_MUTED,
        "marginBottom": "0.75rem",
    }

    layout = html.Div([
        # Top Half Row
        dbc.Row([
            # Left: Map and Slider Controls
            dbc.Col([
                dbc.Card([
                    dbc.CardBody([
                        html.Div(id="stats-map-container", className="d-flex flex-column h-100", children=[
                            html.Div("Geospatial & Spatial Filter", style=section_header_style),
                            
                            # Input Toolbar with inline elements and clean horizontal spacing
                            dbc.Row([
                                # Time Slider Type Selector
                                dbc.Col([
                                    html.Div([
                                        dcc.Dropdown(
                                            placeholder="Select Time Slider Type",
                                            id="stats-time-slider-type-dropdown",
                                            value="day of year",
                                            options=stats_time_slider_type_dropdown,
                                            clearable=False,
                                            style=dropdown_style,
                                            className="custom-dropdown"
                                        )
                                    ], className="w-100")
                                ], width=4),
                                
                                # Map Count Type Selector
                                dbc.Col([
                                    html.Div([
                                        dcc.Dropdown(
                                            placeholder="Select Map Count type",
                                            id="stats-map-count-type-dropdown",
                                            value="Number of Observations",
                                            options=stats_count_type_dropdown,
                                            clearable=False,
                                            style=dropdown_style,
                                            className="custom-dropdown"
                                        )
                                    ], className="w-100")
                                ], width=4),
                                
                                # Interactive Centroid Toggle Button
                                dbc.Col([
                                    dbc.Button(
                                        id="stats-map-centroid-button",
                                        children="Toggle weighted centroid?",
                                        className="w-100 fw-bold btn-interactive",
                                        style=button_style
                                    )
                                ], width=4)
                            ], className="g-2 mb-3 align-items-center"),
                            
                            # Map Component Area
                            dcc.Graph(
                                id="stats-map", 
                                figure={}, 
                                config={"displayModeBar": "hover", "scrollZoom": True},
                                style={"height": "32vh", "borderRadius": "8px", "overflow": "hidden"}
                            )
                        ]),
                        
                        # Time Slider Area
                        html.Div(id="stats-time-slider-container", children=[
                            dcc.Slider(
                                min=0,
                                max=365,
                                step=1,
                                value=30,
                                id="stats-time-slider",
                                className="custom-slider"
                            )
                        ], className="mt-3 px-2")
                    ], className="p-4 d-flex flex-column justify-content-between h-100")
                ], className="h-100 card-hover-effect", style=hover_card_style)
            ], width=8),
            
            # Right: Map Temporal Line Plot
            dbc.Col([
                dbc.Card([
                    dbc.CardBody([
                        html.Div("Temporal Trends", style=section_header_style),
                        html.Div(id="stats-map-line-plot-container", children=[
                            dcc.Graph(
                                id="stats-map-line-plot", 
                                figure={}, 
                                config={"displayModeBar": "hover"},
                                style={"height": "40vh", "borderRadius": "8px"}
                            )
                        ])
                    ], className="p-4 d-flex flex-column h-100")
                ], className="h-100 card-hover-effect", style=hover_card_style)
            ], width=4)
        ], className="mb-4", style={"height": "48vh"}),
        
        # Bottom Half Row
        dbc.Row([
            # Bottom Left: Proximity Analysis Dashboard Module
            dbc.Col([
                dbc.Card([
                    dbc.CardBody([
                        html.Div("Proximity Distribution", style=section_header_style),
                        html.Div(id="stats-proximity-analysis-container", children=[
                            # Header metrics banner
                            html.Div([
                                html.Span("Average Distance to Nearest Bin:", style={"fontSize": "0.78rem", "color": LEEDS_MUTED, "fontWeight": "600"}),
                                html.H4(
                                    id="stats-average-distance-to-bin", 
                                    className="fw-bold my-0 transition-value",
                                    style={"color": LEEDS_BLUE, "fontSize": "1.25rem"}
                                ),
                            ], className="d-flex justify-content-between align-items-center mb-3 pb-2 border-bottom", style={"borderColor": LEEDS_BORDER}),
                            
                            # Custom-styled numeric input block
                            dbc.InputGroup([
                                dbc.InputGroupText("Number of Bins:", className="bg-light border-end-0 fw-semibold", style={"fontSize": "0.78rem", "color": LEEDS_MUTED}),
                                dbc.Input(
                                    id="stats-proximity-nbins", 
                                    type="number", 
                                    placeholder="Bins count...", 
                                    value=5,
                                    className="border-start-0 bg-transparent shadow-none",
                                    style={"fontSize": "0.82rem", "borderRadius": "0 8px 8px 0"}
                                ),
                            ], size="sm", className="mb-3", style={"maxWidth": "230px", "borderRadius": "8px", "overflow": "hidden", "border": f"1px solid {LEEDS_BORDER}"}),

                            dcc.Graph(
                                id="stats-proximity-histogram", 
                                figure={}, 
                                config={"displayModeBar": "hover"},
                                style={"height": "25vh", "borderRadius": "8px"}
                            )
                        ])
                    ], className="p-4 d-flex flex-column h-100")
                ], className="h-100 card-hover-effect", style=hover_card_style)
            ], width=6),
            
            # Bottom Right: Litter Type Profile Analysis Module
            dbc.Col([
                dbc.Card([
                    dbc.CardBody([
                        html.Div("Litter Composition Profile", style=section_header_style),
                        html.Div(id="stats-litter-type-analysis-container", children=[
                            dcc.Graph(
                                id="stats-litter-type-analysis", 
                                figure={}, 
                                config={"displayModeBar": "hover"},
                                style={"height": "34vh", "borderRadius": "8px"}
                            )
                        ])
                    ], className="p-4 d-flex flex-column h-100")
                ], className="h-100 card-hover-effect", style=hover_card_style)
            ], width=6)
        ], style={"height": "42vh"})
        
    ], style={
        "height": "100vh", 
        "padding": "24px", 
        "backgroundColor": LEEDS_BG, 
        "overflow": "hidden",
        "fontFamily": "-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif"
    })
    
    return layout