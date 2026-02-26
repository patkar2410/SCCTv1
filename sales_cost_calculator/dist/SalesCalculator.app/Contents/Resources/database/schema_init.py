from database.db_engine import engine, SessionLocal, Base
from database.models import Product, Customer, TaxRule, Margin, Transaction, TransactionItem
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def init_db():
    """Initialize the database schema and default data."""
    try:
        # Create all tables
        Base.metadata.create_all(bind=engine)
        logger.info("Database tables created successfully.")

        session = SessionLocal()
        
        # Check if default data exists
        if session.query(Margin).filter_by(entity_type='global').first() is None:
            # Insert default global margin
            global_margin = Margin(
                entity_type='global',
                entity_id=None,
                margin_percent=15.00
            )
            session.add(global_margin)
            logger.info("Default global margin initialized.")

        if session.query(TaxRule).count() == 0:
            # Insert default tax rules
            tax_rules = [
                TaxRule(
                    tax_name='VAT',
                    tax_type='percentage',
                    tax_value=18.00,
                    apply_on='selling',
                    sequence_order=1,
                    active=True
                ),
                TaxRule(
                    tax_name='Service Tax',
                    tax_type='percentage',
                    tax_value=5.00,
                    apply_on='cumulative',
                    sequence_order=2,
                    active=True
                )
            ]
            session.add_all(tax_rules)
            logger.info("Default tax rules initialized.")

        session.commit()
        logger.info("Database initialization completed.")
        
    except Exception as e:
        logger.error(f"Error initializing database: {e}")
        session.rollback()
    finally:
        session.close()

if __name__ == "__main__":
    init_db()
