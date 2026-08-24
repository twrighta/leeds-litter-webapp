# This file is for initializing values into database, and only expected to run once, when setting up the database for the first time. 
# It is not expected to be run again after that, and will not be imported into any other files. 
# It is separate from database.py, which is for setting up the database connection and tables

# Database connection setup
import sqlite3 as sl  
import pandas as pd

# create a connection, creates database if it doesn't exist in working directory already
con = sl.connect(database="leeds_litter.db",
                  timeout=10)  

# create a cursor, to interact with the sqllite database
cur = con.cursor()

# create table strings
create_litter_list = """
CREATE TABLE IF NOT EXISTS litter (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    category TEXT,
    quantity INTEGER,
    X FLOAT,
    Y FLOAT,
    description TEXT,
    report_date TEXT
    );
"""

create_litter_lkp = """
CREATE TABLE IF NOT EXISTS lkp_litter (
    category TEXT UNIQUE,
    litter_type TEXT,
    longevity TEXT,
    toxicity INTEGER,
    sources TEXT
    );
"""

create_bin_locs = """
CREATE TABLE IF NOT EXISTS bin_locs (
    id INTEGER PRIMARY KEY,
    ward TEXT,
    latitude FLOAT,
    longitude FLOAT,
    bin_volume TEXT
    );

"""

# Execute table creation query strings
cur.execute(create_litter_list)
cur.execute(create_litter_lkp)
# cur.execute(create_bin_locs)


# Commit changes
con.commit()

# Data for prepopulating litter_lkp. 
# Used keep britain tidy website to help decide on litter categories.
litter_lkp_insert = [
    ("Aerosol", "Metal", "Very Long", 4, "Domestic"),
    ("Bottle (Glass)", "Glass", "Very Long", 2, "Domestic/Retail"),
    ("Bottle (Plastic)", "Plastic", "Very Long", 4, "Domestic/Retail"),
    ("Bottle Cap", "Metal", "Long", 2, "Domestic/Retail"),
    ("Broken Ceramic", "Other Inorganic", "Very Long", 2, "Domestic"),
    ("Cable Tie", "Plastic", "Very Long", 4, "Industry"),
    ("Can", "Metal", "Long", 3, "Domestic/Retail"),
    ("Cardboard", "Organic", "Medium", 1, "Retail/Industry"),
    ("Chewing Gum", "Other Inorganic", "Very Long", 3, "Domestic"),
    ("Cigarette Butt", "Plastic", "Long", 5, "Domestic"),
    ("Clothing", "Fabric", "Long", 2, "Domestic"),
    ("Construction Debris", "Other Inorganic", "Very Long", 2, "Industry"),
    ("Cup (Paper)", "Organic", "Short", 2, "Retail"),
    ("Cup (Plastic)", "Plastic", "Very Long", 4, "Retail"),
    ("Cutlery", "Plastic", "Very Long", 4, "Retail"),
    ("Dog Waste Bag", "Plastic", "Very Long", 4, "Domestic"),
    ("Face Mask", "Fabric", "Long", 3, "Domestic"),
    ("Fishing Line", "Plastic", "Very Long", 5, "Industry"),
    ("Flyer", "Organic", "Short", 1, "Retail"),
    ("Foil", "Metal", "Long", 2, "Domestic/Retail"),
    ("Food Wrapper", "Plastic", "Very Long", 4, "Retail/Domestic"),
    ("Glass Shard", "Glass", "Very Long", 3, "Domestic/Retail"),
    ("Napkin", "Organic", "Very Short", 1, "Retail/Domestic"),
    ("Newspaper", "Organic", "Short", 1, "Domestic/Retail"),
    ("Plastic Bag", "Plastic", "Very Long", 4, "Retail/Domestic"),
    ("Polystyrene Piece", "Plastic", "Very Long", 4, "Retail/Industry"),
    ("Rope", "Fabric", "Very Long", 4, "Industry"),
    ("Rubber Band", "Other Inorganic", "Long", 3, "Retail/Industry"),
    ("Sanitary Product", "Other Inorganic", "Very Long", 5, "Domestic"),
    ("Straw", "Plastic", "Very Long", 4, "Retail"),
    ("Takeaway Container (Foam)", "Other Inorganic", "Medium", 2, "Retail"),
    ("Takeaway Container (Plastic)", "Plastic", "Very Long", 4, "Retail"),
    ("Tyre", "Other Inorganic", "Very Long", 3, "Industry"),
    ("Vape", "Plastic", "Very Long", 5, "Domestic"),
    ("Wet Wipe", "Plastic", "Very Long", 5, "Domestic")
]

# Populate Bin lookup using bin csv
bins_df = pd.read_csv("static/csv/leeds_bins.csv")

bins_df.to_sql("bin_locs", con, if_exists="append", index=False)


# Populate lkp table:
cur.executemany("INSERT OR IGNORE INTO lkp_litter (category, litter_type, longevity, toxicity, sources) VALUES (?, ?, ?, ?, ?)",
litter_lkp_insert)

con.commit()

con.close()




