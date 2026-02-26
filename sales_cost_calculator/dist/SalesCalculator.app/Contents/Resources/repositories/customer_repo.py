from sqlalchemy.orm import Session
from database.models import Customer
from typing import List, Optional

class CustomerRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, customer_data: dict) -> Customer:
        customer = Customer(**customer_data)
        self.db.add(customer)
        self.db.commit()
        self.db.refresh(customer)
        return customer

    def get_by_id(self, customer_id: int) -> Optional[Customer]:
        return self.db.query(Customer).filter(Customer.id == customer_id).first()

    def get_all(self, skip: int = 0, limit: int = 100) -> List[Customer]:
        return self.db.query(Customer).offset(skip).limit(limit).all()

    def update(self, customer_id: int, customer_data: dict) -> Optional[Customer]:
        customer = self.get_by_id(customer_id)
        if customer:
            for key, value in customer_data.items():
                setattr(customer, key, value)
            self.db.commit()
            self.db.refresh(customer)
        return customer

    def delete(self, customer_id: int) -> bool:
        customer = self.get_by_id(customer_id)
        if customer:
            self.db.delete(customer)
            self.db.commit()
            return True
        return False

    def search(self, query: str) -> List[Customer]:
        return self.db.query(Customer).filter(Customer.name.ilike(f"%{query}%")).all()
