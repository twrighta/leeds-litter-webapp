# Pure mapping page, just with filters and options to view the map in different ways (e.g. heatmap, cluster map, etc.)
from datetime import date
from tkinter import Place
from dash import html, dcc
from numpy import minimum
from dashboard.objects import dropdowns, buttons
import dash_bootstrap_components as dbc
from dashboard.callbacks.map import filter_map_data, create_hexbin, create_map_figure, clear_filters
#from dashboard.callbacks.routing import exit_dashboard


# Map page for the dashboard
from datetime import date
from dash import html, dcc
import dash_bootstrap_components as dbc
from dashboard.objects import dropdowns, buttons

def create_map_page() -> html.Div:
    """
    Creates the advanced map view layout with floating configurations and modular controls.
    Maintains all original structural dimensions, component logic, and exact callback IDs.
    """

    # Leeds Brand Palette Variables
    LEEDS_BLUE = "#003B70"
    LEEDS_DARK = "#0F172A"
    LEEDS_MUTED = "#64748B"
    LEEDS_BG = "#F8FAFC"
    LEEDS_BORDER = "#E2E8F0"
    LEEDS_CARD_BG = "#FFFFFF"

    # Refined Card Style 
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

    filter_group_style = {
        "backgroundColor": "#FAFBFD",
        "border": f"1px solid {LEEDS_BORDER}",
        "borderRadius": "10px",
        "padding": "12px",
        "marginBottom": "12px",
    }

    filter_label_style = {
        "fontSize": "0.68rem",
        "fontWeight": "700",
        "letterSpacing": "0.06em",
        "textTransform": "uppercase",
        "color": LEEDS_MUTED,
        "marginBottom": "6px",
        "display": "block",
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
        
        # Top Control Banner (Segmented map button deck + Exit trigger)
        dbc.Row([
            dbc.Col([
                dbc.RadioItems(
                    id="map-filter-map-type",
                    className="btn-group shadow-sm btn-interactive",
                    inputClassName="btn-check",
                    labelClassName="btn btn-outline-primary fw-semibold px-3 py-1",
                    labelCheckedClassName="active",
                    options=[
                        {"label": "Standard Map", "value": "standard"},
                        {"label": "Heatmap View", "value": "heatmap"},
                        {"label": "Hexbin Grid Map", "value": "hexbin"}
                    ],
                    value="standard",
                    style={"borderRadius": "8px", "overflow": "hidden", "fontSize": "0.85rem"}
                )
            ], width=7, className="d-flex align-items-center"),
            
            dbc.Col([
                html.Div(buttons.exit_dashboard_button, className="btn-interactive hover-lift")
            ], width=5, className="d-flex align-items-center justify-content-end")
        ], className="mb-3", style={"height": "5vh"}), 

        # Main Workspace splitting map viewport and modular control sidebar
        dbc.Row([
            # Left Panel: Map Viewport Console
            dbc.Col([
                dbc.Card([
                    dbc.CardBody([
                        html.Div(id="map-map-container", className="d-flex flex-column h-100", children=[
                            dcc.Loading(
                                id="loading-map-map",
                                type="circle",
                                color=LEEDS_BLUE,
                                children=dcc.Graph(
                                    id="map-map",
                                    figure={},
                                    config={"displayModeBar": "hover", "scrollZoom": True},
                                    style={"height": "80vh", "borderRadius": "10px", "overflow": "hidden"}
                                )
                            )
                        ])
                    ], className="p-2 d-flex flex-column h-100") 
                ], className="h-100 card-hover-effect", style=hover_card_style)
            ], width=8),
            
            # Right Panel: Filter Sidebar Console
            dbc.Col([
                dbc.Card([
                    dbc.CardBody([
                        html.Div("Map Filter Console", style=section_header_style),
                        
                        # Scroll Container for grouped control modules
                        html.Div([
                            
                            # Module 1: Temporal & Primary Material Filters
                            html.Div([
                                html.Span("Temporal & Primary Material", style={"fontSize": "0.72rem", "fontWeight": "700", "color": LEEDS_BLUE, "display": "block", "marginBottom": "8px"}),
                                
                                html.Div([
                                    html.Label("Temporal Window", style=filter_label_style),
                                    dcc.DatePickerRange(
                                        min_date_allowed=date(2025, 1, 1),
                                        max_date_allowed=date.today(),
                                        clearable=True,
                                        minimum_nights=1,
                                        id="map-date-picker-range",
                                        className="custom-datepicker w-100 shadow-sm",
                                        placeholder="Enter a date range"
                                    )
                                ], className="mb-3"),

                                html.Div([
                                    html.Label("Litter Type Selection", style=filter_label_style),
                                    dcc.Dropdown(
                                        placeholder="Select a Litter Type",
                                        options=dropdowns.litter_type_dropdown,
                                        id="map-filter-litter-type-dropdown",
                                        clearable=False,
                                        style=dropdown_style,
                                        className="custom-dropdown shadow-sm"
                                    )
                                ], className="mb-2"),

                                html.Div([
                                    html.Label("Litter Item Category", style=filter_label_style),
                                    dcc.Dropdown(
                                        placeholder="Select a Litter Item",
                                        options=dropdowns.litter_category_dropdown,
                                        id="map-filter-litter-category-dropdown",
                                        clearable=False,
                                        style=dropdown_style,
                                        className="custom-dropdown shadow-sm"
                                    )
                                ])
                            ], style=filter_group_style),
                            
                            # Module 2: Vector & Hazard Classification
                            html.Div([
                                html.Span("Vector & Hazard Profile", style={"fontSize": "0.72rem", "fontWeight": "700", "color": LEEDS_BLUE, "display": "block", "marginBottom": "8px"}),

                                html.Div([
                                    html.Label("Toxicity Profile", style=filter_label_style),
                                    dcc.Dropdown(
                                        placeholder="Select a Toxicity",
                                        options=dropdowns.toxicity_dropdown,
                                        id="map-filter-toxicity-dropdown",
                                        clearable=False,
                                        style=dropdown_style,
                                        className="custom-dropdown shadow-sm"
                                    )
                                ], className="mb-2"),

                                html.Div([
                                    html.Label("Generation Source Vector", style=filter_label_style),
                                    dcc.Dropdown(
                                        placeholder="Select a Source",
                                        options=dropdowns.source_dropdown,
                                        id="map-filter-source-dropdown",
                                        clearable=False,
                                        style=dropdown_style,
                                        className="custom-dropdown shadow-sm"
                                    )
                                ], className="mb-2"),

                                html.Div([
                                    html.Label("Material Longevity / Lifecycle", style=filter_label_style),
                                    dcc.Dropdown(
                                        placeholder="Select a Longevity",
                                        options=dropdowns.longevity_dropdown,
                                        id="map-filter-longevity-dropdown",
                                        clearable=False,
                                        style=dropdown_style,
                                        className="custom-dropdown shadow-sm"
                                    )
                                ])
                            ], style=filter_group_style),
                            
                            # Module 3: Volume Classification
                            html.Div([
                                html.Span("Volume Metrics", style={"fontSize": "0.72rem", "fontWeight": "700", "color": LEEDS_BLUE, "display": "block", "marginBottom": "8px"}),

                                html.Div([
                                    html.Label("Observed Volume Class", style=filter_label_style),
                                    dcc.Dropdown(
                                        placeholder="Select a Quantity",
                                        options=dropdowns.quantity_dropdown,
                                        id="map-filter-quantity-dropdown",
                                        clearable=False,
                                        style=dropdown_style,
                                        className="custom-dropdown shadow-sm"
                                    )
                                ])
                            ], style=filter_group_style),

                        ], style={"maxHeight": "62vh", "overflowY": "auto", "paddingRight": "4px"}, className="custom-scrollbar"),

                        # Reset Trigger pinned to base
                        html.Div([
                            dbc.Button(
                                "Clear Filters", 
                                id="map-clear-filters-button", 
                                color="light", 
                                className="w-100 border fw-bold py-2 btn-interactive",
                                style={
                                    "borderRadius": "8px", 
                                    "fontSize": "0.85rem",
                                    "color": LEEDS_MUTED,
                                    "borderColor": LEEDS_BORDER,
                                    "backgroundColor": "#FFFFFF",
                                    "transition": "all 0.2s cubic-bezier(0.16, 1, 0.3, 1)"
                                }
                            )
                        ], className="mt-auto pt-2")
                    ], className="p-4 d-flex flex-column h-100")
                ], className="h-100 card-hover-effect", style=hover_card_style) 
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