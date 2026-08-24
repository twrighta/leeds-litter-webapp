# Callback functions for the homepage of the dashboard - this will update the content of the homepage based on user interactions.
import dash
from dash import Input, Output, State, ctx, dcc
from dashboard.dash_app import dashapp
from dashboard.utils import fetch_combined_litter_lookup_data, create_empty_figure, create_map_figure, convert_quantity_banding_list, convert_quantity_banding_str
from datetime import datetime
import io
import plotly.express as px
from plotly.figure_factory import create_hexbin_mapbox
from plotly.graph_objs import Figure
import polars as pl


# Function to filter df used in the map
def filter_data(category: str,
               source: str,
               quantity: str) -> pl.DataFrame:
    """
    Filter the litter data based on the given category, source, and quantity.
    """
    

    filtered_df = fetch_combined_litter_lookup_data()
    
    # Helper to check if we should actually filter or if it's an "All" value
    def is_filtering(val):
        return val and val not in ["All Categories", "All Litter Types", "All Sources", "All Quantities", "ALL", None]

    # 1. Filter Category
    if is_filtering(category):
        filtered_df = filtered_df.filter(pl.col("litter_type") == category)

    # 2. Filter Source
    if is_filtering(source):
        filtered_df = filtered_df.filter(pl.col("sources") == source)
        
    # 3. Filter Quantity
    if is_filtering(quantity):
        nums = convert_quantity_banding_list(quantity)
        if nums: # Only filter if we got a valid list back
            filtered_df = filtered_df.filter(pl.col("quantity").is_in(nums))

    return filtered_df



# Simple function to calculate the statistics values based on a df
def calculate_statistics(df: pl.DataFrame) -> dict[str, str]:
    if df.is_empty():
        return {
            "total_observations": "0",
            "most_common_category": "N/A",
            "most_common_source": "N/A",
            "average_quantity": "N/A"
        }
        
    # Polars runs all of these computations in parallel in a single multi-threaded pass
    metrics = df.select([
        pl.len().alias("total"),
        pl.col("category_name").mode().first().alias("mode_cat"),
        pl.col("sources").mode().first().alias("mode_src"),
        pl.col("quantity").mean().alias("mean_qty")
    ])

    return {
        "total_observations": str(metrics["total"][0]),
        "most_common_category": str(metrics["mode_cat"][0] or "N/A"),
        "most_common_source": str(metrics["mode_src"][0] or "N/A"),
        "average_quantity": f"{metrics['mean_qty'][0]:.2f}" if metrics["mean_qty"][0] is not None else "N/A"
    }


# Function to combine updating map and statistics into a single callback, so that we don't have to filter the data twice when the user changes the dropdown values. This will be triggered whenever the user changes any of the dropdown values, and it will update both the map and the statistics with the filtered data. The filtering logic is handled in the filter_data function, and the figure creation logic is handled in the create_map_figure function, so this callback just needs to call those functions and return the updated figure and statistics to be displayed on the homepage.
@dashapp.callback(
    [Output("home-map", "figure"),
     Output("stat-total-observations", "children"),
     Output("stat-most-common-category", "children"),
     Output("stat-most-common-source", "children"),
     Output("stat-average-quantity", "children")],
    [Input("home-map", "selectedData"),
     Input("home-filter-litter-type-dropdown", "value"),
     Input("home-filter-quantity-dropdown", "value"),
     Input("home-filter-source-dropdown", "value")]
)
def update_map_and_statistics(selected_data, category, quantity, source):
    # Run the filtering engine EXACTLY once for all layout updates
    filtered_df = filter_data(category=category, source=source, quantity=quantity)
    
    # Slice data further if a map bounding box/lasso exists
    if selected_data and "points" in selected_data:
        selected_ids = [point["pointNumber"] for point in selected_data["points"]]
        working_df = filtered_df.filter(pl.col("id").is_in(selected_ids))
    else:
        working_df = filtered_df

    # Calculate statistics and figure simultaneously from unified context
    stats = calculate_statistics(working_df)
    fig = create_map_figure(filtered_df) # Map shows all filtered points, or updated bounds
    
    return (
        fig, 
        stats["total_observations"], 
        stats["most_common_category"], 
        stats["most_common_source"], 
        stats["average_quantity"]
    )







# Function to download the filtered data as a CSV file when the user clicks the download button. This will just take the currently filtered data (based on the dropdowns and the map selection) and convert it to a CSV file that can be downloaded by the user. We can use the dcc.Download component from Dash to handle the file download, and we can use the to_csv method of the Polars dataframe to convert the filtered data to a CSV string that can be downloaded.
@dashapp.callback(
    Output("download-csv", "data"),
    Input("download-csv-button", "n_clicks"), # Only this triggers the download
    [State("home-map", "selectedData"),       # State doesn't trigger the callback
     State("home-filter-litter-type-dropdown", "value"),
     State("home-filter-quantity-dropdown", "value"),
     State("home-filter-source-dropdown", "value")],
    prevent_initial_call=True # Prevents download firing on page load
)
def download_filtered_data(n_clicks, selected_data, category, quantity, source):
    # n_clicks is managed by Dash; no need to reset it to 0
    if n_clicks is None or n_clicks == 0:
        return dash.no_update

    # Use the current values from State to filter
    if selected_data and "points" in selected_data:
        selected_ids = [point["pointNumber"] for point in selected_data["points"]]
        filtered_df = filter_data(category, source, quantity).filter(
            pl.col("id").is_in(selected_ids)
        )
    else:
        filtered_df = filter_data(category, source, quantity)

    # Filename with timestamp
    file_date = datetime.now().strftime("%Y-%m-%d-%H-%M")
    file_name = f"litter_{file_date}.csv"

    # Polars CSV generation
    output = io.BytesIO()
    filtered_df.write_csv(output)
    
    return dcc.send_bytes(output.getvalue(), file_name)