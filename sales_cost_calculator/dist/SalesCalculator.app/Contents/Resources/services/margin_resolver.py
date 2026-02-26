from repositories.margin_repo import MarginRepository
from repositories.customer_repo import CustomerRepository
from typing import Optional

class MarginResolver:
    """
    Implements Margin Resolution Hierarchy:
    1. Product-specific margin
    2. Customer-specific margin
    3. Global margin
    4. Customer default margin (fallback)
    """
    def __init__(self, margin_repo: MarginRepository, customer_repo: CustomerRepository):
        self.margin_repo = margin_repo
        self.customer_repo = customer_repo

    def resolve_margin(self, product_id: int, customer_id: int) -> float:
        # 1. Check Product-specific margin
        product_margin = self.margin_repo.get_product_margin(product_id)
        if product_margin:
            return product_margin.margin_percent

        # 2. Check Customer-specific margin
        customer_margin = self.margin_repo.get_customer_margin(customer_id)
        if customer_margin:
            return customer_margin.margin_percent

        # 3. Check Global margin
        global_margin = self.margin_repo.get_global_margin()
        if global_margin:
            return global_margin.margin_percent

        # 4. Check Customer default margin (fallback)
        customer = self.customer_repo.get_by_id(customer_id)
        if customer:
            return customer.default_margin

        return 0.0 # Ultimate fallback
