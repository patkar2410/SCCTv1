from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey, CheckConstraint, UniqueConstraint
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from database.db_engine import Base
import datetime

class Product(Base):
    __tablename__ = 'products'

    id = Column(Integer, primary_key=True, autoincrement=True)
    code = Column(String(50), unique=True, nullable=False, index=True)
    name = Column(String(200), nullable=False)
    base_cost = Column(Float, nullable=False)
    category = Column(String(100), index=True)
    status = Column(String(20), default='active', index=True)
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())

    # Constraints
    __table_args__ = (
        CheckConstraint('base_cost >= 0', name='check_base_cost_positive'),
        CheckConstraint("status IN ('active', 'inactive')", name='check_product_status'),
    )

    def __repr__(self):
        return f"<Product(code='{self.code}', name='{self.name}')>"


class Customer(Base):
    __tablename__ = 'customers'

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(200), nullable=False, index=True)
    region = Column(String(100), index=True)
    default_margin = Column(Float, default=0.0)
    status = Column(String(20), default='active', index=True)
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())

    # Relationships
    transactions = relationship("Transaction", back_populates="customer")

    # Constraints
    __table_args__ = (
        CheckConstraint('default_margin >= 0 AND default_margin <= 100', name='check_customer_margin_range'),
        CheckConstraint("status IN ('active', 'inactive')", name='check_customer_status'),
    )

    def __repr__(self):
        return f"<Customer(name='{self.name}', region='{self.region}')>"


class TaxRule(Base):
    __tablename__ = 'tax_rules'

    id = Column(Integer, primary_key=True, autoincrement=True)
    tax_name = Column(String(100), nullable=False)
    tax_type = Column(String(20), nullable=False) # percentage, fixed
    tax_value = Column(Float, nullable=False)
    apply_on = Column(String(20), nullable=False) # base, selling, cumulative
    sequence_order = Column(Integer, nullable=False, default=1, index=True)
    active = Column(Boolean, default=True, index=True)
    created_at = Column(DateTime, default=func.now())

    # Constraints
    __table_args__ = (
        CheckConstraint("tax_type IN ('percentage', 'fixed')", name='check_tax_type'),
        CheckConstraint('tax_value >= 0', name='check_tax_value_positive'),
        CheckConstraint("apply_on IN ('base', 'selling', 'cumulative')", name='check_apply_on'),
    )

    def __repr__(self):
        return f"<TaxRule(name='{self.tax_name}', type='{self.tax_type}', value={self.tax_value})>"


class Margin(Base):
    __tablename__ = 'margins'

    id = Column(Integer, primary_key=True, autoincrement=True)
    entity_type = Column(String(20), nullable=False) # global, customer, product
    entity_id = Column(Integer, nullable=True)
    margin_percent = Column(Float, nullable=False)
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())

    # Constraints
    __table_args__ = (
        CheckConstraint("entity_type IN ('global', 'customer', 'product')", name='check_entity_type'),
        CheckConstraint('margin_percent >= 0 AND margin_percent <= 100', name='check_margin_percent_range'),
        UniqueConstraint('entity_type', 'entity_id', name='uq_entity_margin'),
    )

    def __repr__(self):
        return f"<Margin(type='{self.entity_type}', id={self.entity_id}, percent={self.margin_percent})>"


class Transaction(Base):
    __tablename__ = 'transactions'

    id = Column(Integer, primary_key=True, autoincrement=True)
    customer_id = Column(Integer, ForeignKey('customers.id'), nullable=False, index=True)
    total_base = Column(Float, default=0.0, nullable=False)
    total_margin = Column(Float, default=0.0, nullable=False)
    total_tax = Column(Float, default=0.0, nullable=False)
    grand_total = Column(Float, default=0.0, nullable=False)
    created_at = Column(DateTime, default=func.now(), index=True)
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())

    # Relationships
    customer = relationship("Customer", back_populates="transactions")
    items = relationship("TransactionItem", back_populates="transaction", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Transaction(id={self.id}, customer_id={self.customer_id}, total={self.grand_total})>"


class TransactionItem(Base):
    __tablename__ = 'transaction_items'

    id = Column(Integer, primary_key=True, autoincrement=True)
    transaction_id = Column(Integer, ForeignKey('transactions.id'), nullable=False, index=True)
    product_id = Column(Integer, ForeignKey('products.id'), nullable=False, index=True)
    quantity = Column(Integer, nullable=False)
    base_total = Column(Float, nullable=False)
    margin_percent = Column(Float, nullable=False)
    margin_amount = Column(Float, nullable=False)
    tax_amount = Column(Float, nullable=False)
    final_total = Column(Float, nullable=False)

    # Relationships
    transaction = relationship("Transaction", back_populates="items")
    product = relationship("Product")

    # Constraints
    __table_args__ = (
        CheckConstraint('quantity > 0', name='check_quantity_positive'),
    )

    def __repr__(self):
        return f"<TransactionItem(id={self.id}, product_id={self.product_id}, qty={self.quantity})>"
