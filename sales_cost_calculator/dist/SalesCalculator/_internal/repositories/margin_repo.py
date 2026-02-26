from sqlalchemy.orm import Session
from database.models import Margin
from typing import Optional

class MarginRepository:
    def __init__(self, db: Session):
        self.db = db

    def create_or_update(self, entity_type: str, entity_id: Optional[int], margin_percent: float) -> Margin:
        margin = self.get_margin(entity_type, entity_id)
        if margin:
            margin.margin_percent = margin_percent
        else:
            margin = Margin(entity_type=entity_type, entity_id=entity_id, margin_percent=margin_percent)
            self.db.add(margin)
        
        self.db.commit()
        self.db.refresh(margin)
        return margin

    def get_margin(self, entity_type: str, entity_id: Optional[int]) -> Optional[Margin]:
        query = self.db.query(Margin).filter(Margin.entity_type == entity_type)
        if entity_id is not None:
            query = query.filter(Margin.entity_id == entity_id)
        else:
            query = query.filter(Margin.entity_id.is_(None))
        return query.first()

    def get_global_margin(self) -> Optional[Margin]:
        return self.get_margin('global', None)

    def get_customer_margin(self, customer_id: int) -> Optional[Margin]:
        return self.get_margin('customer', customer_id)

    def get_product_margin(self, product_id: int) -> Optional[Margin]:
        return self.get_margin('product', product_id)
