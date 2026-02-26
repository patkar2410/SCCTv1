from sqlalchemy.orm import Session
from database.models import Product
from typing import List, Optional

class ProductRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, product_data: dict) -> Product:
        product = Product(**product_data)
        self.db.add(product)
        self.db.commit()
        self.db.refresh(product)
        return product

    def get_by_id(self, product_id: int) -> Optional[Product]:
        return self.db.query(Product).filter(Product.id == product_id).first()

    def get_by_code(self, code: str) -> Optional[Product]:
        return self.db.query(Product).filter(Product.code == code).first()

    def get_all(self, skip: int = 0, limit: int = 100) -> List[Product]:
        return self.db.query(Product).offset(skip).limit(limit).all()

    def update(self, product_id: int, product_data: dict) -> Optional[Product]:
        product = self.get_by_id(product_id)
        if product:
            for key, value in product_data.items():
                setattr(product, key, value)
            self.db.commit()
            self.db.refresh(product)
        return product

    def delete(self, product_id: int) -> bool:
        product = self.get_by_id(product_id)
        if product:
            self.db.delete(product)
            self.db.commit()
            return True
        return False

    def search(self, query: str) -> List[Product]:
        return self.db.query(Product).filter(
            (Product.name.ilike(f"%{query}%")) | 
            (Product.code.ilike(f"%{query}%"))
        ).all()
