import os
from pathlib import Path

# Base directory of the application
BASE_DIR = Path(__file__).resolve().parent.parent

# Database configuration
DB_NAME = "sales_cost_calculator.db"
DB_PATH = os.path.join(BASE_DIR, "data")
DB_FILE = os.path.join(DB_PATH, DB_NAME)
DB_URL = f"sqlite:///{DB_FILE}"

# Application settings
APP_NAME = "Sales Commercial Cost Calculator"
APP_VERSION = "1.0.0"
APP_THEME = "System"  # System, Dark, Light
APP_COLOR_THEME = "blue"  # blue, green, dark-blue

# Ensure data directory exists
os.makedirs(DB_PATH, exist_ok=True)
