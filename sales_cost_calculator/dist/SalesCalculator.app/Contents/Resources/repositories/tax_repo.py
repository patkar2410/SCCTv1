from sqlalchemy.orm import Session
from database.models import TaxRule
from typing import List, Optional

class TaxRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, tax_data: dict) -> TaxRule:
        tax = TaxRule(**tax_data)
        self.db.add(tax)
        self.db.commit()
        self.db.refresh(tax)
        return tax

    def get_by_id(self, tax_id: int) -> Optional[TaxRule]:
        return self.db.query(TaxRule).filter(TaxRule.id == tax_id).first()

    def get_all(self) -> List[TaxRule]:
        return self.db.query(TaxRule).order_by(TaxRule.sequence_order).all()

    def get_active_taxes(self) -> List[TaxRule]:
        return self.db.query(TaxRule).filter(TaxRule.active == True).order_by(TaxRule.sequence_order).all()

    def update(self, tax_id: int, tax_data: dict) -> Optional[TaxRule]:
        tax = self.get_by_id(tax_id)
        if tax:
            for key, value in tax_data.items():
                setattr(tax, key, value)
            self.db.commit()
            self.db.refresh(tax)
        return tax

    def delete(self, tax_id: int) -> bool:
        tax = self.get_by_id(tax_id)
        if tax:
            self.db.delete(tax)
            self.db.commit()
            return True
        return False
