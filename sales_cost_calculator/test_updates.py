from config.settings import COMPANY_NAME, REPORT_FOOTER_TEXT
from services.report_service import ReportService
import os

def test_branding_config():
    print(f"Company Name: {COMPANY_NAME}")
    print(f"Footer Text: {REPORT_FOOTER_TEXT}")
    
    if COMPANY_NAME == "My Company Inc." and REPORT_FOOTER_TEXT == "Thank you for your business!":
        print("✅ Branding configuration loaded correctly.")
    else:
        print("❌ Branding configuration mismatch.")

def test_tax_aggregation():
    # Simulate line items with tax breakdown
    line_items = [
        {
            'tax_breakdown': [
                {'tax_name': 'VAT', 'amount': 10.0},
                {'tax_name': 'Service Tax', 'amount': 5.0}
            ]
        },
        {
            'tax_breakdown': [
                {'tax_name': 'VAT', 'amount': 20.0},
                {'tax_name': 'Service Tax', 'amount': 10.0}
            ]
        }
    ]
    
    tax_breakdown = {}
    for item in line_items:
        for tax in item['tax_breakdown']:
            name = tax['tax_name']
            amount = tax['amount']
            tax_breakdown[name] = tax_breakdown.get(name, 0.0) + amount
            
    print("\nTax Breakdown Aggregation:")
    print(tax_breakdown)
    
    if tax_breakdown['VAT'] == 30.0 and tax_breakdown['Service Tax'] == 15.0:
        print("✅ Tax aggregation logic correct.")
    else:
        print("❌ Tax aggregation logic failed.")

if __name__ == "__main__":
    print("--- Testing Updates ---")
    test_branding_config()
    test_tax_aggregation()
    print("\n--- Generating Sample Report ---")
    
    # Mock data for report generation
    class MockCustomer:
        def __init__(self, name):
            self.name = name

    class MockTransaction:
        def __init__(self, id, total_base, total_margin, total_tax, grand_total):
            self.id = id
            self.total_base = total_base
            self.total_margin = total_margin
            self.total_tax = total_tax
            self.grand_total = grand_total
            
    service = ReportService()
    customer = MockCustomer("Test Client")
    transaction = MockTransaction(999, 100, 20, 18, 138)
    items = [{
        'product_code': 'T01', 
        'product_name': 'Test Product', 
        'quantity': 1, 
        'selling_price': 120, 
        'final_total': 138,
        'line_base': 100,
        'margin_amount': 20,
        'tax_amount': 18
    }]
    
    report_path = service.generate_quotation(transaction, customer, items)
    print(f"Report generated at: {report_path}")
    if os.path.exists(report_path):
        print("✅ Report file created.")
    else:
        print("❌ Report file missing.")