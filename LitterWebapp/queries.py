# Raw SQL Queries  as strings for functionality within the LitterWebapp. File originally called models.py

# Adding a new observation of litter to the database.
INSERT_LITTER_OBSERVATION = """
INSERT INTO litter (category, X, Y, report_date)
VALUES (?, ?, ?, ?);
"""

# Query to get all litter observations from the database, ordered by report date (most recent first).
GET_ALL_LITTER_OBSERVATIONS = """
SELECT id, category, X, Y, report_date, quantity, description FROM litter ORDER BY report_date DESC;
"""

# Query to get all litter observations joined with the lookup tables for category and source, so we can display the category and source names instead of just the ids.
GET_ALL_LITTER_OBSERVATIONS_WITH_LOOKUP = """
SELECT a.id, a.category, b.category as category_name, a.X, a.Y, a.report_date, a.quantity, a.description,
b.litter_type, b.longevity, b.toxicity, b.sources
FROM litter a
JOIN lkp_litter b
ON a.category = b.category
"""


# Query to get fly tip observations
GET_FLY_TIP_OBSERVATIONS = """
SELECT a.id, a.category, b.category as category_name, a.X, a.Y, a.report_date, a.quantity, a.description,
b.litter_type, b.longevity, b.toxicity, b.sources
FROM litter a
JOIN lkp_litter b
ON a.category = b.category
WHERE a.category = 'Flytip'
"""

# Query to get all litter observations but only for loading into the map, so no Id needed
GET_LITTER_OBSERVATIONS_FOR_MAP = """
SELECT category, X, Y, report_date, quantity, description FROM litter;
"""

# Query to get all litter observation counts by category, ordered by count (most common first).
GET_LITTER_COUNTS_BY_CATEGORY = """
SELECT category, COUNT(*) as count FROM litter GROUP BY category ORDER BY count DESC;
"""

# Query to get all bin locations from the database, just ID and coordinates. This will be used to display the bin locations on the map, so we can show where the bins are in relation to the litter observations.
GET_BIN_LOCATIONS = """
SELECT OBJECTID, X, Y FROM bin_locs;
"""
