import sys
from database.schema_init import init_db
from ui.app import App
from utils.logger import setup_logger

logger = setup_logger(__name__)

def main():
    logger.info("Starting Sales Commercial Cost Calculator Application...")
    
    # Initialize Database
    logger.info("Initializing database...")
    init_db()
    
    # Start UI Application
    try:
        app = App()
        logger.info("Application GUI started.")
        app.mainloop()
    except Exception as e:
        logger.critical(f"Application crashed: {e}", exc_info=True)
        sys.exit(1)

if __name__ == "__main__":
    main()
