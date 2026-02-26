from services.margin_resolver import MarginResolver
from services.tax_engine import TaxEngine
from repositories.product_repo import ProductRepository
from typing import List, Dict, Any

class PricingEngine:
    def __init__(self, 
                 product_repo: ProductRepository, 
                 margin_resolver: MarginResolver, 
                 tax_engine: TaxEngine):
        self.product_repo = product_repo
        self.margin_resolver = margin_resolver
        self.tax_engine = tax_engine

    def calculate_line_item(self, product_id: int, customer_id: int, quantity: int) -> Dict[str, Any]:
        product = self.product_repo.get_by_id(product_id)
        if not product:
            raise ValueError(f"Product with ID {product_id} not found.")

        # 1. Line Base = Base Cost × Quantity
        base_cost = product.base_cost
        line_base = base_cost * quantity

        # 2. Margin Amount = Line Base × Margin %
        margin_percent = self.margin_resolver.resolve_margin(product_id, customer_id)
        margin_amount = line_base * (margin_percent / 100.0)

        # 3. Selling Price = Line Base + Margin Amount
        selling_price = line_base + margin_amount

        # 4. Calculate Taxes
        tax_result = self.tax_engine.calculate_taxes(line_base, selling_price, quantity)
        tax_amount = tax_result['total_tax']

        # 5. Final Total
        final_total = selling_price + tax_amount

        return {
            'product_id': product_id,
            'product_name': product.name,
            'product_code': product.code,
            'quantity': quantity,
            'unit_base_cost': round(base_cost, 2),
            'line_base': round(line_base, 2),
            'margin_percent': round(margin_percent, 2),
            'margin_amount': round(margin_amount, 2),
            'selling_price': round(selling_price, 2),
            'tax_amount': round(tax_amount, 2),
            'tax_breakdown': tax_result['breakdown'],
            'final_total': round(final_total, 2)
        }

    def calculate_transaction_totals(self, line_items: List[Dict[str, Any]]) -> Dict[str, float]:
        total_base = sum(item['line_base'] for item in line_items)
        total_margin = sum(item['margin_amount'] for item in line_items)
        total_tax = sum(item['tax_amount'] for item in line_items)
        grand_total = sum(item['final_total'] for item in line_items)

        return {
            'total_base': round(total_base, 2),
            'total_margin': round(total_margin, 2),
            'total_tax': round(total_tax, 2),
            'grand_total': round(grand_total, 2)
        }
