from dash import Input, Output, State, ctx, dcc, html, dash
from dashboard.dash_app import dashapp
from dashboard.utils import create_empty_figure, fetch_combined_litter_lookup_data, convert_quantity_banding_list, create_map_figure
from datetime import datetime
import polars as pl
import plotly.figure_factory as ff
from plotly.graph_objs import Figure
import plotly.express as px


# function to check if a given value to filter on exists - if not, we should not filter on it, and just return the unfiltered data for that parameter.
def is_valid_filter(df: pl.DataFrame, value: str) -> bool:
    if value in ["All Categories", "All Sources", "All Quantities", "All Toxicity Levels", "All Longevities", "All Litter Types", None]:
        return False
    else:
        # Check if the value exists in the dataframe for the relevant column
        column_mapping = {
            "litter_type": "litter_type",
            "litter_category": "category_name",
            "toxicity": "toxicity",
            "source": "source",
            "longevity": "longevity",
            "quantity": "quantity"
        }
        for key, column in column_mapping.items():
            if value == key and value not in df[column].unique():
                return False
        return True
    

# function to filter the data based on the options provided in dropdowns
def filter_map_data(start_date: str,
                    end_date: str,
                    litter_type: str,
                    litter_category: str,
                    toxicity: int,
                    source: str,
                    longevity: str,
                    quantity: str):
    filtered_df = fetch_combined_litter_lookup_data()

    # if data is returned, convert report_date to date format for filtering
    if filtered_df.shape[0] > 0:
        filtered_df = filtered_df.with_columns(
    pl.col("report_date")
    .str.to_datetime("%Y-%m-%d %H:%M:%S", strict=False) 
    .dt.date()                                          
)
    
    # Helper to check if we should actually filter or if it's an "All" value
    def is_filtering(val):
        if val not in ["All Categories", "All Sources", "All Quantities", "All Toxicity Levels", "All Longevities", "All Litter Types", None]:
            return True
        else:
            return False

    if is_filtering(start_date):
        start_date_dt = datetime.strptime(start_date, "%Y-%m-%d").date()
        filtered_df = filtered_df.filter(pl.col("report_date") >= start_date_dt)
        
    if is_filtering(end_date):
        end_date_dt = datetime.strptime(end_date, "%Y-%m-%d")  
        filtered_df = filtered_df.filter(pl.col("report_date") <= end_date_dt)

    if is_filtering(litter_type):
        if is_valid_filter(filtered_df, litter_type):
            filtered_df = filtered_df.filter(pl.col("litter_type") == litter_type)

    if is_filtering(litter_category):
        if is_valid_filter(filtered_df, litter_category):
            filtered_df = filtered_df.filter(pl.col("category_name") == litter_category)    
    if is_filtering(toxicity):
        if is_valid_filter(filtered_df, toxicity):
            filtered_df = filtered_df.filter(pl.col("toxicity") == int(toxicity))

    if is_filtering(source):
        if is_valid_filter(filtered_df, source):
            filtered_df = filtered_df.filter(pl.col("sources") == source)

    if is_filtering(longevity):
        if is_valid_filter(filtered_df, longevity):
            filtered_df = filtered_df.filter(pl.col("longevity") == longevity)

    if is_filtering(quantity):
        converted_quantity = convert_quantity_banding_list(quantity)  # convert quantiy dropdown value to actual list to filter on
        if is_valid_filter(filtered_df, quantity):
            filtered_df = filtered_df.filter(pl.col("quantity").is_in(converted_quantity))

    return filtered_df



def create_hexbin(df: pl.DataFrame) -> Figure:
    # filter to bounds of the UK to avoid outliers dominating the hexbin map and ruining the visualisation
    bounded_df = df.filter(
        (pl.col("Y") >= 49.5) & (pl.col("Y") <= 60.9) &
        (pl.col("X") >= -8.6) & (pl.col("X") <= 2.1)
    )

    fig = ff.create_hexbin_map(data_frame=bounded_df,
                                  lat="Y",
                                  lon="X",
                                  nx_hexagon=50,
                                  zoom=13,
                                  opacity=0.5,
                                  labels={"color": "quantity"},
                                  min_count=1,
                                  show_original_data=True,
                                    original_data_marker=dict(size=4, opacity=0.6, color="deeppink"),
                                    center={"lat": 53.7974843997, "lon": -1.5432102250},
                                    map_style="open-street-map"
                                  )

    return fig.update_layout(
        margin={"r":0, "t":0, "l":0, "b":0}
    )


def create_heatmap(df: pl.DataFrame) -> Figure:
    coords = df.select([
        pl.col("Y").median().alias("mean_lat"),
        pl.col("X").median().alias("mean_lon")
    ])
    
    mean_lat = coords["mean_lat"][0] 
    mean_lon = coords["mean_lon"][0] 

    fig = px.density_map(
        data_frame=df,
        lat="Y",
        lon="X",
        radius=30,
        z="quantity"
    )
    
    fig.update_layout(
        legend={"title": "Quantity of Litter"}, 
        mapbox_style="open-street-map",
        mapbox_zoom=13,
        mapbox_center={"lat": mean_lat, "lon": mean_lon},
        margin={"r":0, "t":0, "l":0, "b":0}
    )
    return fig

# Function to return map type based on input of map type dropdown, and the filters
@dashapp.callback(
    Output("map-map", "figure"),
    [Input("map-filter-map-type","value"),
    Input("map-date-picker-range","start_date"),
    Input("map-date-picker-range","end_date"),
    Input("map-filter-litter-type-dropdown", "value"),
    Input("map-filter-litter-category-dropdown","value"),
    Input("map-filter-toxicity-dropdown","value"),
    Input("map-filter-source-dropdown","value"),
    Input("map-filter-longevity-dropdown","value"),
    Input("map-filter-quantity-dropdown","value")]
    )
def display_map_data(map_type: str,
                     start_date: str,
                    end_date: str,
                    litter_type: str,
                    litter_category: str,
                    toxicity: int,
                    source: str,
                    longevity: str,
                    quantity: str):

    df = filter_map_data(start_date, end_date, litter_type, litter_category, toxicity, source, longevity, quantity)  

    # if empty, return empty map
    if df.shape[0] == 0:
        return create_empty_figure()

    match map_type:
        case "standard":
            return create_map_figure(df)  
        case "hexbin":
            return create_hexbin(df)
        case "heatmap":
            return create_heatmap(df)


# Function to clear all filters and return the default map with all data points
@dashapp.callback(
        [#Output("map-map", "figure"),
        Output("map-date-picker-range", "start_date"),
        Output("map-date-picker-range", "end_date"),
        Output("map-filter-litter-type-dropdown", "value"),
        Output("map-filter-litter-category-dropdown","value"),
        Output("map-filter-toxicity-dropdown","value"),
        Output("map-filter-source-dropdown","value"),
        Output("map-filter-longevity-dropdown","value"),
        Output("map-filter-quantity-dropdown","value")],
        Input("map-clear-filters-button", "n_clicks")
    )
def clear_filters(n_clicks):
    if n_clicks is None or n_clicks == 0:
        return dash.no_update
    else:
        return (None, None, "All Litter Types", "All Categories", "All Toxicity Levels", "All Sources", "All Longevities", "All Quantities")