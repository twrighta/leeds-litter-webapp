# Routing callbacks for the Dash app - this will update the page content based on the URL path, allowing for navigation between different pages of the dashboard without needing to reload the entire page.
from dash import html
import dash
from dashboard.dash_app import dashapp
from dash.dependencies import Input, Output
from dashboard.pages.home import create_home_page
from dashboard.pages.map import create_map_page
from dashboard.pages.statistics import create_stats_page
from dashboard.pages.ml import create_ml_page

@dashapp.callback(Output("page-content", "children"),
                Input("page-url", "pathname"))
def display_page(pathname:str) -> html.Div:
    """
    Callback function to update the page content based on the URL path.
    """

    match pathname:
        case "/dash/" | "/dash" | "#":
            return create_home_page()
        case "/dash/map":
            return create_map_page()
        case "/dash/statistics":
            return create_stats_page()
        case "/dash/ml":
            return create_ml_page()
        case _:
            return create_home_page()



# Function to return the user to the homepage of the dashboard when they click the "Exit Dashboard" button - this will be used in the callback for that button, which is defined in dashboard/callbacks/buttons.py
@dashapp.callback(Output("page-url", "href"),
                  Input("exit-dashboard-btn", "n_clicks"))
def exit_dashboard(n_clicks: int) -> str:
    if n_clicks is not None and n_clicks > 0:
        return "/" 
    else:
        return dash.no_update