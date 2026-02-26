from sqlalchemy.orm import Session, joinedload
from database.models import Transaction, TransactionItem
from typing import List, Optional
import datetime

class TransactionRepository:
    def __init__(self, db: Session):
        self.db = db

    def create_transaction(self, customer_id: int, items_data: List[dict], totals: dict) -> Transaction:
        transaction = Transaction(
            customer_id=customer_id,
            total_base=totals['total_base'],
            total_margin=totals['total_margin'],
            total_tax=totals['total_tax'],
            grand_total=totals['grand_total']
        )
        self.db.add(transaction)
        self.db.flush() # Flush to get transaction ID

        for item_data in items_data:
            item = TransactionItem(
                transaction_id=transaction.id,
                product_id=item_data['product_id'],
                quantity=item_data['quantity'],
                base_total=item_data['base_total'],
                margin_percent=item_data['margin_percent'],
                margin_amount=item_data['margin_amount'],
                tax_amount=item_data['tax_amount'],
                final_total=item_data['final_total']
            )
            self.db.add(item)
        
        self.db.commit()
        self.db.refresh(transaction)
        return transaction

    def get_by_id(self, transaction_id: int) -> Optional[Transaction]:
        return self.db.query(Transaction).options(
            joinedload(Transaction.items).joinedload(TransactionItem.product),
            joinedload(Transaction.customer)
        ).filter(Transaction.id == transaction_id).first()

    def get_all(self, skip: int = 0, limit: int = 100) -> List[Transaction]:
        return self.db.query(Transaction).options(
            joinedload(Transaction.customer)
        ).order_by(Transaction.created_at.desc()).offset(skip).limit(limit).all()

    def get_recent(self, limit: int = 5) -> List[Transaction]:
        return self.get_all(limit=limit)

    def get_by_date_range(self, start_date: datetime.datetime, end_date: datetime.datetime) -> List[Transaction]:
        return self.db.query(Transaction).filter(
            Transaction.created_at >= start_date,
            Transaction.created_at <= end_date
        ).order_by(Transaction.created_at.desc()).all()
