from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from datetime import datetime
import os
from config.settings import BASE_DIR, COMPANY_NAME, COMPANY_ADDRESS, COMPANY_PHONE, COMPANY_EMAIL, COMPANY_WEBSITE, REPORT_FOOTER_TEXT

class ReportService:
    def __init__(self):
        self.styles = getSampleStyleSheet()
        self.report_dir = os.path.join(BASE_DIR, "reports")
        os.makedirs(self.report_dir, exist_ok=True)

    def _create_header(self, title):
        elements = []
        
        # Company Info Header
        header_data = [
            [COMPANY_NAME],
            [COMPANY_ADDRESS],
            [f"{COMPANY_PHONE} | {COMPANY_EMAIL}"],
            [COMPANY_WEBSITE]
        ]
        t_header = Table(header_data, colWidths=[6*inch])
        t_header.setStyle(TableStyle([
            ('ALIGN', (0,0), (-1,-1), 'CENTER'),
            ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
            ('FONTSIZE', (0,0), (-1,0), 16),
            ('FONTSIZE', (0,1), (-1,-1), 10),
            ('TEXTCOLOR', (0,0), (-1,-1), colors.darkblue),
        ]))
        elements.append(t_header)
        elements.append(Spacer(1, 0.3*inch))
        
        # Document Title
        elements.append(Paragraph(title, self.styles['Title']))
        elements.append(Spacer(1, 0.2*inch))
        
        return elements

    def generate_quotation(self, transaction, customer, items):
        filename = f"Quotation_{transaction.id}_{datetime.now().strftime('%Y%m%d%H%M%S')}.pdf"
        filepath = os.path.join(self.report_dir, filename)
        
        doc = SimpleDocTemplate(filepath, pagesize=letter)
        elements = self._create_header("QUOTATION")
        
        # Customer & Date Info
        info_data = [
            ["Customer:", customer.name],
            ["Date:", datetime.now().strftime("%Y-%m-%d")],
            ["Quotation #:", f"QT-{transaction.id}"],
            ["Valid Until:", (datetime.now().replace(year=datetime.now().year + 1)).strftime("%Y-%m-%d")] # Valid for 1 year example
        ]
        t_info = Table(info_data, colWidths=[1.5*inch, 4*inch])
        t_info.setStyle(TableStyle([
            ('FONTNAME', (0,0), (0,-1), 'Helvetica-Bold'),
            ('ALIGN', (0,0), (-1,-1), 'LEFT'),
        ]))
        elements.append(t_info)
        elements.append(Spacer(1, 0.3*inch))
        
        # Items Table
        data = [['Product Code', 'Product Name', 'Qty', 'Unit Price', 'Total']]
        
        for item in items:
            # For quotation, we typically show selling price (base + margin)
            unit_price = item['selling_price'] 
            total_price = item['final_total'] # Includes tax
            
            data.append([
                item['product_code'],
                item['product_name'],
                str(item['quantity']),
                f"${unit_price:.2f}",
                f"${total_price:.2f}"
            ])
            
        # Add Totals Row
        data.append(['', '', '', 'Grand Total:', f"${transaction.grand_total:.2f}"])
        
        t_items = Table(data, colWidths=[1.5*inch, 2.5*inch, 0.5*inch, 1*inch, 1*inch])
        t_items.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), colors.grey),
            ('TEXTCOLOR', (0,0), (-1,0), colors.whitesmoke),
            ('ALIGN', (0,0), (-1,-1), 'CENTER'),
            ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
            ('BOTTOMPADDING', (0,0), (-1,0), 12),
            ('BACKGROUND', (0,1), (-1,-1), colors.beige),
            ('GRID', (0,0), (-1,-1), 1, colors.black),
            ('FONTNAME', (-2,-1), (-1,-1), 'Helvetica-Bold'), # Bold Total
        ]))
        elements.append(t_items)
        elements.append(Spacer(1, 0.5*inch))
        
        # Terms
        elements.append(Paragraph("Terms & Conditions:", self.styles['Heading3']))
        terms = """
        1. Payment is due within 30 days.
        2. Goods once sold will not be taken back.
        3. This quotation is subject to change without notice.
        """
        elements.append(Paragraph(terms, self.styles['Normal']))
        
        # Footer
        elements.append(Spacer(1, 0.5*inch))
        elements.append(Paragraph(REPORT_FOOTER_TEXT, self.styles['Normal']))
        
        doc.build(elements)
        return filepath

    def generate_proforma_invoice(self, transaction, customer, items):
        filename = f"Proforma_{transaction.id}_{datetime.now().strftime('%Y%m%d%H%M%S')}.pdf"
        filepath = os.path.join(self.report_dir, filename)
        
        doc = SimpleDocTemplate(filepath, pagesize=letter)
        elements = self._create_header("PROFORMA INVOICE")
        
        # Customer & Date Info
        info_data = [
            ["Bill To:", customer.name],
            ["Date:", datetime.now().strftime("%Y-%m-%d")],
            ["Invoice #:", f"PI-{transaction.id}"],
        ]
        t_info = Table(info_data, colWidths=[1.5*inch, 4*inch])
        t_info.setStyle(TableStyle([
            ('FONTNAME', (0,0), (0,-1), 'Helvetica-Bold'),
            ('ALIGN', (0,0), (-1,-1), 'LEFT'),
        ]))
        elements.append(t_info)
        elements.append(Spacer(1, 0.3*inch))
        
        # Items Table (More detailed for Invoice)
        data = [['Product', 'Qty', 'Base', 'Margin', 'Tax', 'Total']]
        
        for item in items:
            data.append([
                item['product_name'],
                str(item['quantity']),
                f"${item['line_base']:.2f}",
                f"${item['margin_amount']:.2f}",
                f"${item['tax_amount']:.2f}",
                f"${item['final_total']:.2f}"
            ])
            
        # Add Summary Rows
        data.append(['', '', '', '', 'Total Base:', f"${transaction.total_base:.2f}"])
        data.append(['', '', '', '', 'Total Margin:', f"${transaction.total_margin:.2f}"])
        data.append(['', '', '', '', 'Total Tax:', f"${transaction.total_tax:.2f}"])
        data.append(['', '', '', '', 'Grand Total:', f"${transaction.grand_total:.2f}"])
        
        t_items = Table(data, colWidths=[2*inch, 0.5*inch, 1*inch, 1*inch, 1*inch, 1*inch])
        t_items.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), colors.darkblue),
            ('TEXTCOLOR', (0,0), (-1,0), colors.whitesmoke),
            ('ALIGN', (0,0), (-1,-1), 'CENTER'),
            ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
            ('BOTTOMPADDING', (0,0), (-1,0), 12),
            ('GRID', (0,0), (-1,-4), 1, colors.black), # Grid for items only
            ('ALIGN', (-2,-4), (-1,-1), 'RIGHT'), # Align totals to right
            ('FONTNAME', (-2,-1), (-1,-1), 'Helvetica-Bold'), # Bold Grand Total
        ]))
        elements.append(t_items)
        elements.append(Spacer(1, 0.5*inch))
        
        # Footer
        elements.append(Paragraph(REPORT_FOOTER_TEXT, self.styles['Normal']))
        
        doc.build(elements)
        return filepath