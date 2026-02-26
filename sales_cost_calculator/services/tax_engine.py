from repositories.tax_repo import TaxRepository
from typing import List, Dict, Any

class TaxEngine:
    def __init__(self, tax_repo: TaxRepository):
        self.tax_repo = tax_repo

    def calculate_taxes(self, base_price: float, selling_price: float, quantity: int) -> Dict[str, Any]:
        """
        Calculates taxes sequentially based on sequence_order.
        Supports:
        - Percentage: apply on base, selling, or cumulative
        - Fixed: multiply by quantity
        """
        active_taxes = self.tax_repo.get_active_taxes()
        tax_breakdown = []
        total_tax_amount = 0.0
        cumulative_price = selling_price

        for tax in active_taxes:
            tax_amount = 0.0
            
            if tax.tax_type == 'fixed':
                tax_amount = tax.tax_value * quantity
            elif tax.tax_type == 'percentage':
                if tax.apply_on == 'base':
                    tax_amount = (tax.tax_value / 100.0) * base_price
                elif tax.apply_on == 'selling':
                    tax_amount = (tax.tax_value / 100.0) * selling_price
                elif tax.apply_on == 'cumulative':
                    tax_amount = (tax.tax_value / 100.0) * cumulative_price
            
            # Update cumulative price for the next tax in sequence if needed
            cumulative_price += tax_amount
            total_tax_amount += tax_amount
            
            tax_breakdown.append({
                'tax_id': tax.id,
                'tax_name': tax.tax_name,
                'amount': round(tax_amount, 2)
            })

        return {
            'total_tax': round(total_tax_amount, 2),
            'breakdown': tax_breakdown
        }
