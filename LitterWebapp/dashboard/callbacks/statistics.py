
import time
from dash import Input, Output, State, ctx, dcc, html, dash
from polars.datatypes.classes import R
from dashboard.dash_app import dashapp
from dashboard.utils import create_empty_figure, fetch_combined_litter_lookup_data, convert_quantity_banding_list, create_map_figure, get_bin_locations
from dash import dcc
import polars as pl
import plotly.express as px
import plotly.graph_objects as go
from plotly.graph_objects import Figure
import polars_distance as pld
import numpy as np

# Function to modify the time slider for the map and return the new type of slider contained within a Div
@dashapp.callback(
    Output("stats-time-slider-container", "children"),
    Input("stats-time-slider-type-dropdown", "value")
)
def modify_time_slider(time_slider_type: str) -> dcc.Slider:

    if time_slider_type == "day of year":
        return html.Div(dcc.Slider(
            min=0,
            max=365,
            step=1,
            value=30,
            marks={i: f"{i} days" for i in range(0, 366, 30)},
            tooltip={"placement": "bottom", "always_visible": True},
            id="stats-time-slider"
        ),
                        id="stats-time-slider-container")
    # A slider by day for the whole period of data collection, so the max value will be the number of days between the earliest and latest report date in the data. 
    elif time_slider_type == "day - whole period":
        df = convert_report_date_column(fetch_combined_litter_lookup_data())
        num_years = (df["report_date"].max() - df["report_date"].min()).days / 365  # currently returns 

        return html.Div(dcc.Slider(
        min=0,
        max=365 * num_years, 
        step=1,
        value=0,
        marks={i: f"{int(i/365)} years" for i in range(0, int(365 * num_years) + 1, 365)},
        tooltip={"placement": "bottom", "always_visible": True},
        id="stats-time-slider"
    ),
                        id="stats-time-slider-container")

    elif time_slider_type == "week number":
        return html.Div(dcc.Slider(
            min=0,
            max=52,
            step=1,
            value=0,
            marks={i: f"{i}" for i in range(0, 53, 1)},
            tooltip={"placement": "bottom", "always_visible": True},
            id="stats-time-slider"
        ),
                        id="stats-time-slider-container")

    elif time_slider_type == "month":
        return html.Div(dcc.Slider(
            min=1,
            max=12,
            step=1,
            value=1,
            marks=["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"],
            tooltip={"placement": "bottom", "always_visible": True},
            id="stats-time-slider"
        ),
                        id="stats-time-slider-container")

    elif time_slider_type == "year":
        return html.Div(dcc.Slider(
            min=0,
            max=365,
            step=365,
            value=0,
            marks={i: f"{i//365} years" for i in range(0, 366, 365)},
            tooltip={"placement": "bottom", "always_visible": True},
            id="stats-time-slider"
        ),
                        id="stats-time-slider-container")
    else:
        raise ValueError("Invalid time slider type. Must be one of 'day', 'week', 'month', or 'year'.")



# Function to convert dataframe report_date column type
def convert_report_date_column(df: pl.DataFrame) -> pl.DataFrame:
    return df.with_columns(pl.col("report_date")
    .str.to_date("%Y-%m-%d", strict=False) 
    .dt.date()                                          
)

# helper function simple and pass the dataframe into it
def filter_map_by_time(df: pl.DataFrame, time_slider_value: int, time_slider_type: str, count_type: str) -> pl.DataFrame:

    # Convert date column using the dataframe passed in
    df = convert_report_date_column(df)
    
    if time_slider_value is None:
        return df

    # Only this one is working correctly so far, the others are not filtering the data at all, which suggests that there is something wrong with the way the new columns are being created for the other time slider types. I need to check that the new columns are being created correctly and that they contain the expected values, and then check that the filtering is working correctly based on those new columns.
    if time_slider_type == "day of year":
        df = df.with_columns(pl.col("report_date").dt.ordinal_day().alias("Day_of_year"))
        return df.filter(pl.col("Day_of_year") <= time_slider_value)
        # return modify_dataframe_for_count_type(df.filter(pl.col("Day_of_year") <= time_slider_value), count_type, time_slider_type) 

    elif time_slider_type == "day - whole period":
        df = df.with_columns(((pl.col("report_date") - pl.col("report_date").min()).dt.total_days().alias("Day")))
        return df.filter(pl.col("Day") <= time_slider_value)
       # return modify_dataframe_for_count_type(df.filter(pl.col("Day") <= time_slider_value), count_type, time_slider_type)

    elif time_slider_type == "week number":
        df = df.with_columns((pl.col("report_date").dt.ordinal_day() // 7).alias("Week_Number"))
        return df.filter(pl.col("Week_Number") <= time_slider_value)
        # return modify_dataframe_for_count_type(df.filter(pl.col("Week_Number") <= time_slider_value), count_type, time_slider_type)

    elif time_slider_type == "month":
        df = df.with_columns((pl.col("report_date").dt.month()).alias("Month"))
        return df.filter(pl.col("Month") <= time_slider_value)
        # return modify_dataframe_for_count_type(df.filter(pl.col("Month") <= time_slider_value), count_type, time_slider_type)

    elif time_slider_type == "year":
        df = df.with_columns((pl.col("report_date").dt.year() - pl.col("report_date").min().dt.year()).alias("Year"))
        return df.filter(pl.col("Year") <= time_slider_value)
        # return modify_dataframe_for_count_type(df.filter(pl.col("Year") <= time_slider_value), count_type, time_slider_type)


# Function to modify the dataframe by count type specifically for the line plot, so that the y-axis of the line plot shows the correct count type based on the user's selection in the count type dropdown. For number of observations, we can just add a new column with a value of 1 for each row, and then group by the time slider type and sum that column to get the number of observations for each time period. For total quantity, we can just group by the time slider type and sum the quantity column to get the total quantity for each time period. The dataframe returned for the line plot will have two columns: the time slider type (e.g. day of year, week number, month, year) and the count type (e.g. number of observations or total quantity), which can be used to create the line plot for the map with the correct count type on the y-axis based on the user's selection in the count type dropdown. The dataframe returned for the map itself will be the original dataframe filtered by the time slider value and type, which can be used to create the map with the correct data points based on the user's selection in the time slider and time slider type dropdowns.
def modify_dataframe_for_lineplot(df: pl.DataFrame, count_type: str, time_slider_type: str) -> pl.DataFrame:

    time_slider_type_map = {
        "day of year": "Day_of_year",
        "day - whole period": "Day",
        "week number": "Week_Number",
        "month": "Month",
        "year": "Year"
    }

    grouping_column_name = time_slider_type_map[time_slider_type]


    if count_type == "Number of Observations":
        return df.with_columns(pl.lit(1).alias("Number of Observations")).group_by(grouping_column_name).agg(pl.col("Number of Observations").sum()).sort(grouping_column_name)  # Sort by the grouping column to ensure the line plot is in the correct order on the x-axis)

    elif count_type == "Total Quantity":
        return df.with_columns(pl.col("quantity").alias("Total Quantity")).group_by(grouping_column_name).agg(pl.col("Total Quantity").sum()).sort(grouping_column_name)  # Sort by the grouping column to ensure the line plot is in the correct order on the x-axis)




# helper function to modify dataframe based on the type of output requested (Total Quantity / Number of Observations) - this will be used to modify the dataframe before creating the line plot for the map, so that the y-axis of the line plot shows the correct count type based on the user's selection in the count type dropdown.
def modify_dataframe_for_count_type(df: pl.DataFrame, count_type: str, time_slider_type: str) -> pl.DataFrame:
    """
    return a list of dataframes, first for the line plot, second for the map itself, based on the count type selected by the user in the count type dropdown. 
    For number of observations, we can just add a new column with a value of 1 for each row, and then group by the time slider type and sum that column to get the number of observations for each time period. For total quantity, we can just group by the time slider type and sum the quantity column to get the total quantity for each time period. The dataframe returned for the line plot will have two columns: the time slider type (e.g. day of year, week number, month, year) and the count type (e.g. number of observations or total quantity), which can be used to create the line plot for the map with the correct count type on the y-axis based on the user's selection in the count type dropdown. The dataframe returned for the map itself will be the original dataframe filtered by the time slider value and type, which can be used to create the map with the correct data points based on the user's selection in the time slider and time slider type dropdowns.
    """

    # mapping for the time slider type value (from the dropdown) to the actual column names in the dataframe
    time_slider_type_map = {
        "day of year": "Day_of_year",
        "day - whole period": "Day",
        "week number": "Week_Number",
        "month": "Month",
        "year": "Year"
    }
    if count_type == "Number of Observations":

        return df.with_columns(pl.lit(1).alias("Number of Observations"))
    # this only works for line plot, it wont work for the map itself, because the map needs the raw data to plot the points, but the line plot needs the aggregated data to plot the line, so we need to return a different dataframe for the line plot based on the count type. For number of observations, we can just add a new column with a value of 1 for each row, and then group by the time slider type and sum that column to get the number of observations for each time period. For total quantity, we can just group by the time slider type and sum the quantity column to get the total quantity for each time period.
    elif count_type == "Total Quantity":
        return df.with_columns(pl.col("quantity").alias("Total Quantity")).group_by(by=time_slider_type_map[time_slider_type]).agg(pl.col("Total Quantity").sum())
    else:
        raise ValueError("Invalid count type. Must be one of 'Number of Observations' or 'Total Quantity'.")


# Callback that updates the map component
@dashapp.callback(
    Output("stats-map", "figure"),
    [Input("stats-time-slider", "value"),
     Input("stats-time-slider-type-dropdown", "value"),
     Input("stats-map-count-type-dropdown", "value"),
     Input("stats-map-centroid-button","n_clicks")],
     prevent_initial_call=True
)
def update_map(time_slider_value: int, time_slider_type: str, count_type: str, centroid_button_toggle: int) -> Figure:
    
    if time_slider_value is None:
        return create_empty_figure()
        
    
    # Pass arguments in the correct order: (dataframe, integer, string)
    geo_filtered_df = filter_map_by_time(fetch_combined_litter_lookup_data(), time_slider_value, time_slider_type, count_type) 

    map_center = {"lat": geo_filtered_df["Y"].mean(), "lon": geo_filtered_df["X"].mean()} if geo_filtered_df.shape[0] > 0 else {"lat": 0, "lon": 0}  # Center the map on the average lat and lon of the filtered data, or default to (0,0) if there are no points to avoid errors in the map rendering
    get_zoom_height = geo_filtered_df["Y"].max() - geo_filtered_df["Y"].min() if geo_filtered_df.shape[0] > 0 else 1  # Get the height of the bounding box of the filtered data to use as a basis for setting the zoom level of the map, or default to 1 if there are no points to avoid errors in the map rendering

    # Testing centroid line trace
    calculate_centroid_line_trace(geo_filtered_df, time_slider_type, count_type)

    # Recalculated weighted centroid if used
    weighted_centroid = toggle_weighted_centroid(centroid_button_toggle, geo_filtered_df)
    
    if centroid_button_toggle is None or centroid_button_toggle == 0:
        return create_map_figure(geo_filtered_df).update_layout({ "map_center": map_center, "map_zoom": 13 - get_zoom_height * 10 })
    
    if centroid_button_toggle % 2 == 0:
        return create_map_figure(geo_filtered_df).update_layout({ "map_center": map_center, "map_zoom": 13 - get_zoom_height * 10 })
    else:
        # Create a list of red that gets darker based on the higher timestep values, so that the line trace of the movement of the weighted centroid over time has a gradient color that gets darker as it gets closer to the current timestep based on the time slider type. This will allow us to see the movement of the weighted centroid over time with a visual indication of how recent each point in time is based on the color gradient of the line trace.
        red_colours = [f"rgba(255, 0, 0, {(i / len(geo_filtered_df))})" for i in range(len(geo_filtered_df))]

        fig = create_map_figure(geo_filtered_df).add_trace(go.Scattermap(
                lat=weighted_centroid["lat"].to_list(),
                lon=weighted_centroid["lon"].to_list(),
                mode='markers',
                marker=dict(size=20, color=red_colours),
                name='Weighted Centroid'
            ))

        # Also add the line trace of the movement of the weighted centroid over time if the toggle is on, so that we can see how the weighted centroid moves over time based on the user's selection in the time slider and count type dropdowns. This will require calculating the weighted centroid for each timestep up to the current timestep based on the time slider type, and then creating a line trace using those centroids to show the movement of the weighted centroid over time.
        fig.add_trace(calculate_centroid_line_trace(geo_filtered_df, time_slider_type, count_type))

        return fig.update_layout({ "map_center": map_center, "map_zoom": 13 - get_zoom_height * 10 })  # Update the layout of the figure to center it on the map center and set the zoom level based on the height of the bounding box

 

# function to create map line plot, no callbacks in this one, just a function that takes in a dataframe and creates a line plot based on the time slider type and count type. This will be called by the callback to update the line plot whenever the user changes the time slider value, time slider type, or count type. The dataframe passed into this function should already be filtered based on the time slider value and type, and the count type, so this function just needs to create the line plot based on that data.
def create_map_line_plot(df: pl.DataFrame) -> Figure:
    """
    pass in a dataframe that has already been filtered by the time slider value and type, and the count type, and create a line plot using plotly express to show the trend of the count type over time based on the time slider type. The x-axis will be the time slider type (e.g. day of year, week number, month, year) and the y-axis will be the count type (e.g. number of observations or total quantity). The title of the graph will also reflect the count type and time slider type.
    """

    try:
        x_col_value = [colname for colname in ["Day_of_year", "Day", "Week_Number", "Month", "Year"] if colname in df.columns][0]  # Get the name of the time slider type column that is in there
        y_col_value = [colname for colname in ["Number of Observations", "Total Quantity"] if colname in df.columns][0]  # Get the name of the count type column that is in there]

    except:
            return create_empty_figure()
    if x_col_value and y_col_value:
        fig = px.line(df, x=x_col_value, y=y_col_value)
        fig.update_layout(xaxis_title=str(x_col_value).replace("_"," "), yaxis_title=y_col_value, template="simple_white")

        # Further update if the time slider type is month, to show the month names on the x-axis instead of the month numbers, so that it is more user friendly and easier to understand for the user when they are looking at the line plot for the month time slider type.
        if x_col_value == "Month":
            month_mapping = {1: "Jan", 2: "Feb", 3: "Mar", 4: "Apr", 5: "May", 6: "Jun", 7: "Jul", 8: "Aug", 9: "Sep", 10: "Oct", 11: "Nov", 12: "Dec"}
            fig.update_layout(xaxis=dict(tickmode='array', tickvals=list(month_mapping.keys()), ticktext=list(month_mapping.values())))

    else:
        fig = create_empty_figure()

    return fig


@dashapp.callback(
    Output("stats-map-line-plot", "figure"),
    [Input("stats-time-slider", "value"),
        Input("stats-time-slider-type-dropdown", "value"),
        Input("stats-map-count-type-dropdown", "value")],
        prevent_initial_call=True
)
def update_map_line_plot(time_slider_value: int, time_slider_type: str, count_type: str) -> Figure:
    # filter / format dataframe based on time slider value, time slider type, and count type
    df = filter_map_by_time(fetch_combined_litter_lookup_data(), time_slider_value, time_slider_type, count_type).sort("report_date", descending=False)  # Order by report date to ensure the line plot is in the correct order on the x-axis)

    #convert dataframe to be suitable for the line plot based on the count type and time slider type, so that the x-axis of the line plot shows the correct time slider type (e.g. day of year, week number, month, year) and the y-axis shows the correct count type (e.g. number of observations or total quantity) based on the user's selection in the count type dropdown and time slider type dropdown.
    converted_df = modify_dataframe_for_lineplot(df, count_type, time_slider_type)

    return create_map_line_plot(converted_df)


# Weighted centroid dynamics - this will show how the weighted centroid of the litter observations changes over time based on the time slider value and type, and the count type. The weighted centroid will be calculated based on the latitude and longitude of the observations, and the weight will be based on the count type (e.g. number of observations or total quantity). This will be displayed as a line plot with the x-axis showing the time slider type (e.g. day of year, week number, month, year) and the y-axis showing the distance of the weighted centroid from a fixed point (e.g. the city center) over time. This will allow us to see if there are any trends in the spatial distribution of litter over time based on the user's selection in the time slider and count type dropdowns.
def calculate_weighted_centroid(df: pl.DataFrame) -> pl.DataFrame:
    """
    Calculate the weighted centroid of the litter observations based on the latitude and longitude of the observations, and the weight based on the count type (e.g. number of observations or total quantity). The dataframe returned will have three columns: the time slider type (e.g. day of year, week number, month, year), the distance of the weighted centroid from a fixed point (e.g. the city center), and the count type (e.g. number of observations or total quantity). This will allow us to see if there are any trends in the spatial distribution of litter over time based on the user's selection in the time slider and count type dropdowns.
    """
    observation_weights = df["quantity"] if "quantity" in df.columns else pl.lit(1)  # Use quantity as weight if it exists, otherwise use a weight of 1 for each observation
    weighted_avg_lat = (df["Y"] * observation_weights).sum() / observation_weights.sum()
    weighted_avg_lon = (df["X"] * observation_weights).sum() / observation_weights.sum()

    centroid_df = pl.DataFrame(
        {
            "lat": [float(weighted_avg_lat)],
            "lon": [float(weighted_avg_lon)]
        }
    )
    return centroid_df

# if user toggles weighted centroid, calculate and return a dataframe (single row)
def toggle_weighted_centroid(weighted_centroid_toggle: int, df: pl.DataFrame) -> pl.DataFrame:
    if weighted_centroid_toggle is not None or weighted_centroid_toggle == 0:
        centroid_df = calculate_weighted_centroid(df)
        return centroid_df



############ Line trace behind the weighted centroid ##################
def calculate_centroid_line_trace(df: pl.DataFrame, time_slider_type: str, count_type: str) -> Figure:
    """
    At a given point, create a line trace that has the movement of the weighted centroid over each timestep up to the given timestep. It should already have undergone
    the filtering in filter_map_by_time, so the dataframe passed into this function should already be filtered based on the time slider value and type.
    Return a list(?) that can be added as a trace
    """

    time_slider_type_map = {
        "day of year": "Day_of_year",
        "day - whole period": "Day",
        "week number": "Week_Number",
        "month": "Month",
        "year": "Year"
    }

    if df is not None and df.shape[0] > 0:
        timesteps = sorted(df[time_slider_type_map[time_slider_type]].unique().to_list())

        # This creates a list of dataframes of 2 columns lat and lon, where each dataframe is the weighted centroid for each timestep up to the current timestep, so that we can create a line trace of the movement of the weighted centroid over time. We can then concatenate these dataframes together to create a single dataframe with the lat and lon of the weighted centroid for each timestep, which can be used to create a line trace on the map.
        timestep_centroids = [calculate_weighted_centroid(df.filter(pl.col(time_slider_type_map[time_slider_type]) == timestep)) for timestep in timesteps]

        # Concatenate the list of dataframes into a single dataframe with the lat and lon of the weighted centroid for each timestep
        concatenated_centroids = pl.concat(timestep_centroids)

        # Add the timesteps as a column to the concatenated dataframe so that we can use it to create a line trace with the correct order of points based on the time slider type
        concatenated_centroids = concatenated_centroids.insert_column(0, pl.Series(name=time_slider_type_map[time_slider_type], values=timesteps))

        # red colours for line trace - you cant have a line trace that changes colour throughout, but you can have a li
        red_colours = [f"rgba(255, 0, 0, {(i / len(df))})" for i in range(len(df))]

        # Create a line trace using the concatenated dataframe with the lat and lon of the weighted centroid for each timestep, and the timesteps as the x-axis values for the line trace, so that we can see the movement of the weighted centroid over time based on the time slider type. The line trace will have the lat and lon of the weighted centroid for each timestep, and the x-axis will show the timesteps based on the time slider type (e.g. day of year, week number, month, year).
        line_trace = go.Scattermap(
            lat=concatenated_centroids["lat"].to_list(),
            lon=concatenated_centroids["lon"].to_list(),
            mode='lines+markers',
            marker=dict(size=10, color=red_colours),
            line=dict(width=0.5, color="rgb(255, 0, 0)"),
            name='Centroid Movement',
            hovertext=[f"{time_slider_type_map[time_slider_type]}: {timestep}" for timestep in concatenated_centroids[time_slider_type_map[time_slider_type]].to_list()]
        )

    if df is None or df.shape[0] == 0:
        return create_empty_figure()
    else:
        return line_trace




############## Proximity analysis #######################

def filter_dataframe_for_proximity_analysis(df: pl.DataFrame, time_slider_value: int, time_slider_type: str) -> pl.DataFrame:
    """
    This function will filter the dataframe based on the time slider value and type, so that we can use that filtered dataframe to calculate the distance of each litter observation to the nearest bin, and then create a histogram of the average amount of litter in each distance band from a bin. This will allow us to see if there are any trends in the amount of litter based on proximity to bins over time based on the user's selection in the time slider and time slider type dropdowns.
    """
    # Convert date column using the dataframe passed in
    df = convert_report_date_column(df)
    
    if time_slider_value is None:
        return df
    if time_slider_type == "day of year":
        df = df.with_columns(pl.col("report_date").dt.ordinal_day().alias("Day_of_year"))
        return df.filter(pl.col("Day_of_year") <= time_slider_value)
    elif time_slider_type == "day - whole period":
        df = df.with_columns(((pl.col("report_date") - pl.col("report_date").min()).dt.total_days().alias("Day")))
        return df.filter(pl.col("Day") <= time_slider_value)
    elif time_slider_type == "week number":
        df = df.with_columns((pl.col("report_date").dt.ordinal_day() // 7).alias("Week_Number"))
        return df.filter(pl.col("Week_Number") <= time_slider_value)
    elif time_slider_type == "month":
        df = df.with_columns((pl.col("report_date").dt.month()).alias("Month"))
        return df.filter(pl.col("Month") <= time_slider_value)
    elif time_slider_type == "year":
        df = df.with_columns((pl.col("report_date").dt.year() - pl.col("report_date").min().dt.year()).alias("Year"))
        return df.filter(pl.col("Year") <= time_slider_value)


# Function to return the average distance of litter to a bin, filtered to a selected area if selected, and based on time slider value/type.
@dashapp.callback(
    Output("stats-average-distance-to-bin", "children"),
    [Input("stats-map","selectedData"),
     Input("stats-time-slider", "value"),
     Input("stats-time-slider-type-dropdown", "value")]
)
def calculate_average_distance_to_bin(selected_df: pl.DataFrame, time_slider_value: int, time_slider_type: str) -> float:

    # Retrieve df of all bins
    bin_df = get_bin_locations()

    # filter dataframe based on time slider value and type
    filtered_df = filter_dataframe_for_proximity_analysis(fetch_combined_litter_lookup_data(), time_slider_value, time_slider_type)

    # filter the filtered dataframe based on the selected area on the map, if there is a selection, so that we can calculate the average distance of litter to a bin based on the user's selection in the time slider and time slider type dropdowns, and also based on their selection of an area on the map. If there is no selection, then we will calculate the average distance of all litter observations to a bin based on the time slider value and type.
    if selected_df is not None and "points" in selected_df:
        selected_points = selected_df["points"]
        selected_lats = [point["lat"] for point in selected_points]
        selected_lons = [point["lon"] for point in selected_points]
        # Filter the dataframe to include only observations that are within the bounding box of the selected points
        filtered_df = filtered_df.filter(
            (pl.col("Y").is_in(selected_lats)) &
            (pl.col("X").is_in(selected_lons))
        )


    # combine bin locations and litter observations into a single dataframe
    cmatrix_df = (
    bin_df.select([pl.col("y").alias("lat1"), pl.col("x").alias("lon1")])
    .join(filtered_df.select([pl.col("id"), pl.col("Y").alias("lat2"), pl.col("X").alias("lon2")]), how="cross"))

    results = cmatrix_df.select([
        pl.col("id"),
        pl.struct(
            pl.col("lat1").alias("latitude"), 
            pl.col("lon1").alias("longitude")
        ).alias("bin_coord"),
        pl.struct(
            #pl.col("id"),
            pl.col("lat2").alias("latitude"), 
            pl.col("lon2").alias("longitude")
        ).alias("litter_coord")
    ]).select(
        # Invoke the custom `.dist.haversine` expression extension
        pl.col("id"),
        pl.col("bin_coord").dist.haversine("litter_coord", "km").alias("distance_km")
    )

    # Group the results df by id and get the minimum distance for each litter observation to get the distance to the nearest bin for each observation, so that we can create a histogram of the average amount of litter in each distance band from a bin based on the distance to the nearest bin for each observation, rather than based on the distance to all bins, which will give us a more accurate picture of the distribution of litter based on proximity to bins.
    grouped = results.select(pl.col("id"), pl.col("distance_km")).group_by("id").agg(pl.col("distance_km").min().alias("distance_km"))

    # Extract the native mean directly inside Polars 
    median_distance = grouped["distance_km"].median()

    # return average distance (meters)
    if grouped is None or grouped.shape[0] == 0 or median_distance is None:
        return "No data available for the selected filters to calculate average distance to bins."
    return round(median_distance * 1000, 2)  # Convert distance from km to meters for the output
    

# Function to return a histogram of the average amount of litter within certain distance bands from a bin, e.g. 0-100m, 100-200m, 200-500m, 500m-1km, 1km+, so that we can see if there are any trends in the amount of litter based on proximity to bins. This will be displayed as a table with the distance bands as rows and the average amount of litter in each distance band as the values in the table.
@dashapp.callback(
    Output("stats-proximity-histogram", "figure"),
    [Input("stats-map","selectedData"),
     Input("stats-time-slider", "value"),
     Input("stats-time-slider-type-dropdown", "value"),
     Input("stats-proximity-nbins", "value")],
     prevent_initial_call=True)
def calculate_litter_distribution_by_distance(selected_data: dict, time_slider_value, time_slider_type, nbins: int) -> Figure:
    # Retrieve df of all bins
    bin_df = get_bin_locations()

    # get all locations of litter observations, filtered by time slider value and type
    all_litter_df = fetch_combined_litter_lookup_data()

    if selected_data is not None:
        # Get the ids of the selected data points on the map
        selected_ids = [point["pointNumber"] for point in selected_data["points"]]  

        # Filter the data based on the selected ids and the dropdown filters
        selected_df = all_litter_df.filter(pl.col("id").is_in(selected_ids))

    else:
        selected_df = all_litter_df

    # Get the filtered selection of the df, Might need a new method to just filter the df for the proximity analysis, because the current filter_map_by_time method also modifies the dataframe based on the count type, which is not what we want for the proximity analysis, we just want to filter the dataframe based on the time slider value and type, and then use that filtered dataframe to calculate the distance of each litter observation to the nearest bin, and then create a histogram of the average amount of litter in each distance band from a bin. So we might need to create a new method that just filters the dataframe based on the time slider value and type, without modifying it based on the count type, so that we can use that filtered dataframe for the proximity analysis without affecting the line plot for the map.
    selected_df = filter_dataframe_for_proximity_analysis(selected_df, time_slider_value, time_slider_type)
        
    # combine bin locations and litter observations into a single dataframe
    cmatrix_df = (
    bin_df.select([pl.col("y").alias("lat1"), pl.col("x").alias("lon1")])
    .join(selected_df.select([pl.col("id"), pl.col("Y").alias("lat2"), pl.col("X").alias("lon2")]), how="cross"))

    # Create column of distances from each litter observation to each bin using the Haversine formula, which calculates the distance between two points on the Earth's surface based on their latitude and longitude. This will allow us to calculate the distance of each litter observation to each bin, and then we can filter to the minimum distance for each litter observation to get the distance to the nearest bin for each observation, which we can then use to create a histogram of the average amount of litter in each distance band from a bin.
    results = cmatrix_df.select([
        pl.col("id"),
        pl.struct(
            pl.col("lat1").alias("latitude"), 
            pl.col("lon1").alias("longitude")
        ).alias("bin_coord"),
        pl.struct(
            #pl.col("id"),
            pl.col("lat2").alias("latitude"), 
            pl.col("lon2").alias("longitude")
        ).alias("litter_coord")
    ]).select(
        # Invoke the custom `.dist.haversine` expression extension
        pl.col("id"),
        pl.col("bin_coord").dist.haversine("litter_coord", "km").alias("distance_km")
    )

    # Group the results df by id and get the minimum distance for each litter observation to get the distance to the nearest bin for each observation, so that we can create a histogram of the average amount of litter in each distance band from a bin based on the distance to the nearest bin for each observation, rather than based on the distance to all bins, which will give us a more accurate picture of the distribution of litter based on proximity to bins.
    grouped = results.select(pl.col("id"), pl.col("distance_km")).group_by("id").agg(pl.col("distance_km").min().alias("distance_km"))

    # convert to meters
    grouped = grouped.with_columns(pl.col("distance_km") * 1000)  # Convert distance from km to meters for the histogram bins
    
    # Create a histogram plot with the count of litter observations in each distance band
    fig = px.histogram(grouped, x="distance_km", nbins=nbins, title="Distribution of Litter by Distance to Bins")

    fig.update_layout(xaxis_title="Distance to Nearest Bin (m)", yaxis_title="Count of Litter Observations", title="Distribution of Litter by Distance to Bins", template="simple_white", hovermode=False)

    return fig

############### Litter Type Analysis ########################
def create_litter_type_plot(df: pl.DataFrame) -> Figure:
    """
    Create a plotly pie figure to show the distribution of litter types in the data. This will be displayed as a pie chart showing the proportion of each litter type in the data, and it will be based on the user's selection in the time slider and count type dropdowns, so that they can see how the distribution of litter types changes over time based on their selections.
    """
    if df.shape[0] == 0:
        return create_empty_figure()

    category_order = sorted(df["category_name"].unique().to_list())  # alphabetical order of categories for the legend

    fig = px.pie(df, names="category_name", category_orders={"category_name": category_order})
    fig.update_layout(legend_title="Litter Type", template="simple_white", hovermode=False)
    return fig


@dashapp.callback(
    Output("stats-litter-type-analysis", "figure"),
    [Input("stats-time-slider", "value"),
     Input("stats-time-slider-type-dropdown", "value"),
     Input("stats-map-count-type-dropdown", "value")],
     prevent_initial_call=True)
def update_litter_type_plot(time_slider_value: int, time_slider_type: str, count_type: str) -> Figure:
    """
    Updates and replots the litter type distribution pie chart based on the user's selection in the time slider and count type dropdowns. This will be called by a Dash callback whenever the user changes the time slider value, time slider type, or count type, and it will update the pie chart to show the distribution of litter types based on those selections.
    """
    filtered_df = filter_map_by_time(fetch_combined_litter_lookup_data(), time_slider_value, time_slider_type, count_type)
    return create_litter_type_plot(filtered_df)

