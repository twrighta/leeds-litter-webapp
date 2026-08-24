# Utility functions for the dashboard app.
from datetime import date
from functools import cache, lru_cache
from database import get_db_connection
import sqlite3
import polars as pl
import plotly.express as px
from plotly.graph_objs import Figure
from queries import GET_ALL_LITTER_OBSERVATIONS, GET_ALL_LITTER_OBSERVATIONS_WITH_LOOKUP, GET_BIN_LOCATIONS, GET_FLY_TIP_OBSERVATIONS
import plotly.graph_objects as go



# Fetch all litter data from the database and return as a Polars dataframe. This will be used by the different pages of the dashboard to display the litter data in different ways (e.g. on a map, in graphs, etc.)
@lru_cache(maxsize=5)
def fetch_litter_data() -> pl.DataFrame:
    """
    Fetch all litter data (unfiltered) from the database and return as a Polars dataframe.
    """
    query = GET_ALL_LITTER_OBSERVATIONS
    
    conn = get_db_connection()
    cur = conn.cursor()

    litter = cur.execute(query).fetchall()

    # convert results to polars df
    litter = pl.DataFrame(litter,
                          strict=False,
                          schema=[desc[0] for desc in cur.description],
                          orient="row")

    conn.close()


    return litter

# Fetch all litter data joined with all the lookup tables (just a larger query, so not always wanted to be called)
@lru_cache(maxsize=5)  # Cache the result of this function in memory, since the lookup data is unlikely to change frequently and it will improve performance by reducing the number of database queries we need to make. We can just call this function once when the app starts up, and then store the resulting dataframe in a global variable that can be accessed by the different pages of the dashboard.
def fetch_combined_litter_lookup_data() -> pl.DataFrame:
    """
    Fetch all litter data joined with the lookup tables (for category and source),
    so we can display the category and source names instead of just the ids. Return as a Polars dataframe.

    Also cache this data in memory so that we don't have to query the database every time we want to display the data on the map or in the statistics. This is because the lookup tables are unlikely to change frequently, and it will improve performance by reducing the number of database queries we need to make. We can just call this function once when the app starts up, and then store the resulting dataframe in a global variable that can be accessed by the different pages of the dashboard.
    """
    query = GET_ALL_LITTER_OBSERVATIONS_WITH_LOOKUP
    conn = get_db_connection()
    cur = conn.cursor()

    litter = cur.execute(query).fetchall()

    # convert results to polars df
    litter = pl.DataFrame(litter,
                          strict=False,
                          schema=[desc[0] for desc in cur.description],
                          orient="row")

    conn.close()
    return litter


# Fetch just fly tip data from the database and return as a Polars dataframe. This will be used by the fly tip pages of the dashboard to display the fly tip data in different ways (e.g. on a map, in graphs, etc.)
@lru_cache(maxsize=5)
def fetch_flytip_data() -> pl.DataFrame:
    query = GET_FLY_TIP_OBSERVATIONS
    conn = get_db_connection()
    cur = conn.cursor()

    litter = cur.execute(query).fetchall()

    # convert results to polars df
    litter = pl.DataFrame(litter,
                          strict=False,
                          schema=[desc[0] for desc in cur.description],
                          orient="row")

    conn.close()
    return litter


# Plot to return if no data is provided to the map (e.g. if the user filters the data down to 0 observations, or if they haven't selected any data on the map yet). This will just be a blank map with a message saying "No data to display".
def create_empty_figure() -> go.Figure:
    fig = go.Figure()
    fig.update_layout(
        title="No data to display",
        xaxis={"visible": False},
        yaxis={"visible": False},
        annotations=[
            {
                "text": "No data to display. Please adjust your filters or select a different area on the map.",
                "xref": "paper",
                "yref": "paper",
                "showarrow": False,
                "font": {"size": 16}
            }
        ],
        legend={"title": "Legend"}
    )
    return fig


# Function to create a basic map figure based on the filtered data and return it to be displayed on the homepage
def create_map_figure(df: pl.DataFrame) -> Figure:

    if df.shape[0] == 0:
        return create_empty_figure()  # Return an empty figure if there are no observations to display

    # If data is provided, create a standard scatter map figure with the data points, and use the category name as the color of the points.
    category_order = sorted(df["category_name"].unique().to_list())  
    fig = px.scatter_map(df, lat="Y", lon="X", color="category_name", category_orders={"category_name": category_order})
    fig.update_layout(mapbox_style="open-street-map", mapbox_zoom=13, mapbox_center={"lat": df["Y"].mean(), "lon": df["X"].mean()},
                      margin={"r":0,"t":0,"l":0,"b":0},
                      hoverlabel={"bgcolor": "white",
                                  "font_size":12,
                                  "font_family": "Rockwell"},
                      legend={"title": "Category"})
    return fig  


# Function to convert quantity integer into the bandings for filtering
def convert_quantity_banding_str(quantity: int) -> list:
    if quantity == 1:
        return "1"
    elif quantity > 1 and quantity <=5:
        return "2-5"
    elif quantity >5 and quantity <=10:
        return "6-10"
    else:
        return "10+"

# Functin to convert string bandings of quantity into lists of integers:
def convert_quantity_banding_list(quantity_banding: str) -> list:
    # Handle if its not been selected:
    if not quantity_banding or "All" in str(quantity_banding):
        return None

    if quantity_banding == "1":
        return [1]
    elif quantity_banding == "2-5":
        return [2, 3, 4, 5]
    elif quantity_banding == "6-10":
        return [6, 7, 8, 9 , 10]
    else:
        return [n for n in range(10, 1000)]


# Function to extract all bin locations
@lru_cache(maxsize=5)
def get_bin_locations() -> pl.DataFrame:
    query = GET_BIN_LOCATIONS
    conn = get_db_connection()
    cur = conn.cursor()

    bins = cur.execute(query).fetchall()

    # convert results to polars df
    bins = pl.DataFrame(bins,
                          strict=False,
                          schema=[desc[0] for desc in cur.description],
                          orient="row")

    conn.close()
    return bins
