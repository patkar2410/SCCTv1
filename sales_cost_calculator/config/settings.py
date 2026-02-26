import os
import json
from pathlib import Path

# Base directory of the application
BASE_DIR = Path(__file__).resolve().parent.parent

# Database configuration
DB_NAME = "sales_cost_calculator.db"
DB_PATH = os.path.join(BASE_DIR, "data")
DB_FILE = os.path.join(DB_PATH, DB_NAME)
DB_URL = f"sqlite:///{DB_FILE}"

# Application settings defaults
APP_NAME = "Sales Commercial Cost Calculator"
APP_VERSION = "1.0.0"
APP_THEME = "System"  # System, Dark, Light
APP_COLOR_THEME = "blue"  # blue, green, dark-blue

# Report Branding Configuration defaults
COMPANY_NAME = "My Company Inc."
COMPANY_ADDRESS = "123 Business Street, Tech City, TC 12345"
COMPANY_PHONE = "+1 (555) 123-4567"
COMPANY_EMAIL = "contact@mycompany.com"
COMPANY_WEBSITE = "www.mycompany.com"
REPORT_FOOTER_TEXT = "Thank you for your business!"

# Config persistence
CONFIG_FILE = os.path.join(BASE_DIR, "config", "config.json")

def load_config():
    global APP_THEME, APP_COLOR_THEME, COMPANY_NAME, COMPANY_ADDRESS, COMPANY_PHONE, COMPANY_EMAIL, COMPANY_WEBSITE, REPORT_FOOTER_TEXT
    
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, 'r') as f:
                config = json.load(f)
                
            APP_THEME = config.get("APP_THEME", APP_THEME)
            APP_COLOR_THEME = config.get("APP_COLOR_THEME", APP_COLOR_THEME)
            COMPANY_NAME = config.get("COMPANY_NAME", COMPANY_NAME)
            COMPANY_ADDRESS = config.get("COMPANY_ADDRESS", COMPANY_ADDRESS)
            COMPANY_PHONE = config.get("COMPANY_PHONE", COMPANY_PHONE)
            COMPANY_EMAIL = config.get("COMPANY_EMAIL", COMPANY_EMAIL)
            COMPANY_WEBSITE = config.get("COMPANY_WEBSITE", COMPANY_WEBSITE)
            REPORT_FOOTER_TEXT = config.get("REPORT_FOOTER_TEXT", REPORT_FOOTER_TEXT)
        except Exception as e:
            print(f"Error loading config: {e}")

def save_config(new_config):
    try:
        with open(CONFIG_FILE, 'w') as f:
            json.dump(new_config, f, indent=4)
        return True
    except Exception as e:
        print(f"Error saving config: {e}")
        return False

# Ensure data directory exists
os.makedirs(DB_PATH, exist_ok=True)
os.makedirs(os.path.dirname(CONFIG_FILE), exist_ok=True)

# Load config on startup
load_config()
