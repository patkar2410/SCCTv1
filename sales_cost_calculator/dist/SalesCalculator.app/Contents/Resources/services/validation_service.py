import re
from typing import Dict, List, Any, Optional

class ValidationService:
    @staticmethod
    def validate_product(data: Dict[str, Any]) -> List[str]:
        errors = []
        if not data.get('code'):
            errors.append("Product code is required.")
        if not data.get('name'):
            errors.append("Product name is required.")
        
        try:
            base_cost = float(data.get('base_cost', 0))
            if base_cost < 0:
                errors.append("Base cost must be non-negative.")
        except (ValueError, TypeError):
            errors.append("Invalid base cost format.")
            
        return errors

    @staticmethod
    def validate_customer(data: Dict[str, Any]) -> List[str]:
        errors = []
        if not data.get('name'):
            errors.append("Customer name is required.")
        
        try:
            margin = float(data.get('default_margin', 0))
            if not (0 <= margin <= 100):
                errors.append("Default margin must be between 0 and 100.")
        except (ValueError, TypeError):
            errors.append("Invalid margin format.")
            
        return errors

    @staticmethod
    def validate_tax_rule(data: Dict[str, Any]) -> List[str]:
        errors = []
        if not data.get('tax_name'):
            errors.append("Tax name is required.")
        if data.get('tax_type') not in ['percentage', 'fixed']:
            errors.append("Invalid tax type.")
        if data.get('apply_on') not in ['base', 'selling', 'cumulative']:
            errors.append("Invalid apply on rule.")
            
        try:
            value = float(data.get('tax_value', 0))
            if value < 0:
                errors.append("Tax value must be non-negative.")
        except (ValueError, TypeError):
            errors.append("Invalid tax value format.")
            
        return errors

    @staticmethod
    def validate_transaction(customer_id: Optional[int], items: List[Dict[str, Any]]) -> List[str]:
        errors = []
        if not customer_id:
            errors.append("Customer selection is required.")
        if not items:
            errors.append("At least one product must be added to the transaction.")
        
        for i, item in enumerate(items):
            if not item.get('product_id'):
                errors.append(f"Product is missing for item {i+1}.")
            try:
                qty = int(item.get('quantity', 0))
                if qty <= 0:
                    errors.append(f"Quantity must be greater than zero for item {i+1}.")
            except (ValueError, TypeError):
                errors.append(f"Invalid quantity for item {i+1}.")
                
        return errors
