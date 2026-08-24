# FastAPI routes and application route, including mounting Dash app inside FastAPI so they run on the same port
from datetime import datetime
#from dashboard.dash_app import app as dash_app # import dash_app  # Import the Dash app from the dashboard.py file, which will be mounted inside FastAPI
from dashboard.dash_layout import dashapp  # Import the Dash app layout, which will be used to set up the overall structure of the dashboard
import json
from fastapi import APIRouter, FastAPI, Form, Request, Response
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.middleware.wsgi import WSGIMiddleware  # For mounting the Dash app, which is a WSGI application, inside FastAPI
from pydantic import BaseModel
from database import get_db_connection
from queries import GET_LITTER_OBSERVATIONS_FOR_MAP
from typing import Annotated  # For type annotations of form data in FastAPI routes


# initialize the app
app = FastAPI()

# create a router, which can be used to group related routes together.
router = APIRouter()

# mount the static files, so that they can be accessed at the /static URL path. This is where CSS, JS, and images will be served from.
app.mount("/static", StaticFiles(directory="static"), name="static")

# Setup Jinja2 Templates, to look in the templates directory for HTML files to render. This is where our HTML templates will be stored.
templates = Jinja2Templates(directory="templates")

# Define your Home Route
@app.get("/", response_class=HTMLResponse)
async def read_home(request: Request):
    # This renders 'index.html' and passes the 'request' object (required by Jinja2)
    return templates.TemplateResponse("index.html", {"request": request, "title": "Leeds Litter Tracker"})

# Define an Dashboard Route 
@app.get("/dashboard", response_class=HTMLResponse)
async def read_dashboard(request: Request):
    return templates.TemplateResponse("dashboard.html", {"request": request, "title": "Dashboard"})

# Litter input form GET route - This will render the form for reporting litter, and the form submission will be handled by a separate POST route (not shown here).
@app.get("/report-litter", response_class=HTMLResponse)
async def report_litter(request: Request):
    return templates.TemplateResponse("report_litter.html", {"request": request, "title": "Report Litter"})

# Required format Submitting a litter observation
class LitterObservation(BaseModel):
    category: str
    quantity: int
    description: str
    X: float
    Y: float

# Litter input form POST route - This will receive the data submitted from the litter report form, and for now just returns a confirmation message with the submitted data. In a full implementation, this is where you would add code to save the observation to the database.
@router.post("/submit-litter")
async def submit_litter(
    category: Annotated[str, Form()],
    latitude: Annotated[float, Form()],
    longitude: Annotated[float, Form()],
    description: Annotated[str, Form()] = None,  # optional description field, defaulting to None if not provided
    quantity: Annotated[int, Form()] = 1  # optional quantity field, defaulting to 1 if not provided
):

    # connect to database
    con = get_db_connection()
    cur = con.cursor()

    # query to insert the new observation into the database.
    submit_litter_query = """
    INSERT INTO litter (category, quantity, description, X, Y, report_date)
    VALUES (?, ?, ?, ?, ?, ?)
    """
    
    # get current time for the report_date field in the database, which will automatically record when the observation was submitted.
    current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # execute the query with the provided data, and commit the transaction to save it to the database.
    cur.execute(submit_litter_query, (category, quantity, description, longitude, latitude, current_time))

    # commit the transaction and close the connection to the database.
    con.commit()
    con.close()

    # Redirect the user back to the homepage after submitting the form, so they can see their observation on the map.
    return RedirectResponse(url="/?submitted=true", status_code=303)


# Load points on the homepage map - This route will be called by the JavaScript on the homepage to get the litter observation data for displaying on the map. It returns a JSON response with the data needed for the map markers.
@router.get("/map-data")
async def get_map_data():
    con = get_db_connection()
    cur = con.cursor()
    data = cur.execute(GET_LITTER_OBSERVATIONS_FOR_MAP).fetchall()
    con.close()

    # Convert the data to a list of dictionaries, which is easier to work with in JavaScript. Each dictionary represents a litter observation with its category and coordinates.
    dict_data = [{"category": row["category"],
                 "X": row["X"],
                "Y": row["Y"],
                "quantity": row["quantity"],
                "description": row["description"],
                "report_date": row["report_date"]
                } for row in data]


    # Convert dictionary to JSON response, which will be consumed by the JavaScript on the frontend to display the markers on the map.
    json_data = json.dumps(dict_data, indent=4, default=str)

    return Response(content=json_data, media_type="application/json")


# Load bin locations on the homepage map
@router.get("/bin-data")
async def get_bin_data():
    con = get_db_connection()
    cur = con.cursor()
    data = cur.execute("SELECT OBJECTID, X, Y, ROAD_NAME, LOCATIONGROUP, MODEL, LINER, FREQUENCY FROM bin_locs").fetchall()
    con.close()
    dict_data = [{"id": row["OBJECTID"],
                 "X": row["X"],
                 "Y": row["Y"],
                 "road_name": row["ROAD_NAME"],
                 "location_group": row["LOCATIONGROUP"],
                 "model": row["MODEL"],
                 "volume": row["LINER"],
                 "empty_frequency": row["FREQUENCY"]
                } for row in data]
    json_data = json.dumps(dict_data, indent=4, default=str)

    return Response(content=json_data, media_type="application/json")


# Mount the Dash app at the /dashboard URL path, so that when users navigate to /dashboard they will see the Dash dashboard.
app.mount("/dash", WSGIMiddleware(dashapp.server))





# Include the router in the main app, so that the routes defined in the router are active in the application.
app.include_router(router)