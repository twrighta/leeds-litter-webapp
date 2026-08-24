# Initializing the Dash app
import dash
from dash import Dash
import dash_bootstrap_components as dbc

# Instantiate the Dash app with Bootstrap CSS for styling
dash._dash_renderer._set_react_version("18.2.0")
dashapp = Dash(
    __name__,
    external_stylesheets=[dbc.themes.BOOTSTRAP],
    suppress_callback_exceptions=True,
    title="Litter Dashboard",
    requests_pathname_prefix="/dash/"
)

