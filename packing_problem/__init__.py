"""Database initialization code."""
from pathlib import Path

from packing_problem.database import initialize_database, load_warehouse

# WAREHOUSE will be shared across modules and is capitalized to distinguish from the module warehouse.py. It is not a
# constant as its containers and packages will be added to it.
# In regards to the database file, if it doesn't exist, one is initialized on the spot.
DATABASE_FILE = Path("packing_problem.db")
if not DATABASE_FILE.exists():
    initialize_database(DATABASE_FILE)
WAREHOUSE = load_warehouse(DATABASE_FILE)
