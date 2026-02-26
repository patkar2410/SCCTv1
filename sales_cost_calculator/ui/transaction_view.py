import customtkinter as ctk
from tkinter import messagebox, ttk
from database.db_engine import SessionLocal
from repositories.product_repo import ProductRepository
from repositories.customer_repo import CustomerRepository
from repositories.tax_repo import TaxRepository
from repositories.margin_repo import MarginRepository
from repositories.transaction_repo import TransactionRepository
from services.margin_resolver import MarginResolver
from services.tax_engine import TaxEngine
from services.pricing_engine import PricingEngine
from services.validation_service import ValidationService
from services.report_service import ReportService
import os
import subprocess
import sys

class ToolTip:
    def __init__(self, widget, text):
        self.widget = widget
        self.text = text
        self.tooltip_window = None
        self.widget.bind("<Enter>", self.show_tooltip)
        self.widget.bind("<Leave>", self.hide_tooltip)

    def show_tooltip(self, event=None):
        x, y, _, _ = self.widget.bbox("insert")
        x += self.widget.winfo_rootx() + 25
        y += self.widget.winfo_rooty() + 20

        self.tooltip_window = ctk.CTkToplevel(self.widget)
        self.tooltip_window.wm_overrideredirect(True)
        self.tooltip_window.wm_geometry(f"+{x}+{y}")

        label = ctk.CTkLabel(self.tooltip_window, text=self.text, fg_color="gray20", corner_radius=5, padx=10, pady=5)
        label.pack()

    def hide_tooltip(self, event=None):
        if self.tooltip_window:
            self.tooltip_window.destroy()
            self.tooltip_window = None

class TransactionView(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent, corner_radius=0, fg_color="transparent")
        self.parent = parent
        self.line_items = []
        self.totals = {'total_base': 0, 'total_margin': 0, 'total_tax': 0, 'grand_total': 0}
        self.report_service = ReportService()
        self.tax_breakdown_details = {} # Store tax details for tooltip
        
        # Grid layout
        self.grid_columnconfigure(0, weight=3) # Left panel (Inputs & List)
        self.grid_columnconfigure(1, weight=1) # Right panel (Totals & Actions)
        self.grid_rowconfigure(0, weight=1)
        
        self.create_widgets()
        
    def create_widgets(self):
        # --- Left Panel ---
        self.left_panel = ctk.CTkFrame(self, fg_color="transparent")
        self.left_panel.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        self.left_panel.grid_rowconfigure(2, weight=1)
        self.left_panel.grid_columnconfigure(0, weight=1)

        # 1. Customer Selection
        self.cust_frame = ctk.CTkFrame(self.left_panel)
        self.cust_frame.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        
        ctk.CTkLabel(self.cust_frame, text="Select Customer:", font=ctk.CTkFont(weight="bold")).pack(side="left", padx=10, pady=10)
        
        self.customer_var = ctk.StringVar()
        self.customer_combo = ctk.CTkComboBox(self.cust_frame, variable=self.customer_var, width=300, command=self.on_customer_change)
        self.customer_combo.pack(side="left", padx=10, pady=10)
        
        # 2. Add Product
        self.prod_frame = ctk.CTkFrame(self.left_panel)
        self.prod_frame.grid(row=1, column=0, sticky="ew", pady=(0, 10))
        
        ctk.CTkLabel(self.prod_frame, text="Add Product:", font=ctk.CTkFont(weight="bold")).pack(side="left", padx=10, pady=10)
        
        self.product_var = ctk.StringVar()
        self.product_combo = ctk.CTkComboBox(self.prod_frame, variable=self.product_var, width=250)
        self.product_combo.pack(side="left", padx=5, pady=10)
        
        ctk.CTkLabel(self.prod_frame, text="Qty:").pack(side="left", padx=5)
        self.qty_entry = ctk.CTkEntry(self.prod_frame, width=60)
        self.qty_entry.insert(0, "1")
        self.qty_entry.pack(side="left", padx=5)
        
        self.add_btn = ctk.CTkButton(self.prod_frame, text="Add", width=60, command=self.add_item)
        self.add_btn.pack(side="left", padx=10)

        # 3. Items Table
        self.tree_frame = ctk.CTkFrame(self.left_panel)
        self.tree_frame.grid(row=2, column=0, sticky="nsew")
        
        columns = ('code', 'name', 'qty', 'base', 'margin', 'tax', 'total')
        self.tree = ttk.Treeview(self.tree_frame, columns=columns, show='headings')
        
        self.tree.heading('code', text='Code')
        self.tree.heading('name', text='Product')
        self.tree.heading('qty', text='Qty')
        self.tree.heading('base', text='Base Total')
        self.tree.heading('margin', text='Margin Amt')
        self.tree.heading('tax', text='Tax Amt')
        self.tree.heading('total', text='Line Total')
        
        self.tree.column('code', width=80)
        self.tree.column('qty', width=50)
        self.tree.column('base', width=80)
        self.tree.column('margin', width=80)
        self.tree.column('tax', width=80)
        self.tree.column('total', width=80)
        
        self.tree.pack(fill="both", expand=True)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(self.tree_frame, orient="vertical", command=self.tree.yview)
        scrollbar.pack(side="right", fill="y")
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.bind("<Double-1>", self.on_remove_item)

        # --- Right Panel ---
        self.right_panel = ctk.CTkFrame(self, corner_radius=10)
        self.right_panel.grid(row=0, column=1, sticky="nsew", padx=10, pady=10)
        
        ctk.CTkLabel(self.right_panel, text="Transaction Summary", font=ctk.CTkFont(size=20, weight="bold")).pack(pady=20)
        
        self.lbl_base = self.create_summary_row("Total Base:")
        self.lbl_margin = self.create_summary_row("Total Margin:")
        self.lbl_tax = self.create_summary_row("Total Tax:")
        
        ttk.Separator(self.right_panel).pack(fill="x", padx=20, pady=10)
        
        self.lbl_total = self.create_summary_row("Grand Total:", font_size=24)
        
        ctk.CTkButton(self.right_panel, text="Save Transaction", command=self.save_transaction, height=50, font=ctk.CTkFont(size=16, weight="bold")).pack(side="bottom", fill="x", padx=20, pady=20)
        
        # Report Buttons
        self.btn_frame = ctk.CTkFrame(self.right_panel, fg_color="transparent")
        self.btn_frame.pack(side="bottom", fill="x", padx=20, pady=5)
        
        ctk.CTkButton(self.btn_frame, text="Generate Quotation", command=self.generate_quotation, fg_color="green").pack(side="left", fill="x", expand=True, padx=(0, 5))
        ctk.CTkButton(self.btn_frame, text="Proforma Invoice", command=self.generate_proforma, fg_color="orange").pack(side="right", fill="x", expand=True, padx=(5, 0))
        
        ctk.CTkButton(self.right_panel, text="Clear All", fg_color="firebrick", command=self.clear_all).pack(side="bottom", fill="x", padx=20, pady=(0, 10))

    def create_summary_row(self, label_text, font_size=16, tooltip_text=None):
        frame = ctk.CTkFrame(self.right_panel, fg_color="transparent")
        frame.pack(fill="x", padx=20, pady=5)
        
        label = ctk.CTkLabel(frame, text=label_text, font=ctk.CTkFont(size=font_size))
        label.pack(side="left")
        
        value_lbl = ctk.CTkLabel(frame, text="$0.00", font=ctk.CTkFont(size=font_size, weight="bold"))
        value_lbl.pack(side="right")
        
        if tooltip_text:
            ToolTip(value_lbl, tooltip_text)
            
        return value_lbl

    def refresh(self):
        self.load_customers()
        self.load_products()

    def load_customers(self):
        session = SessionLocal()
        try:
            repo = CustomerRepository(session)
            customers = repo.get_all()
            self.customers_map = {f"{c.name} ({c.id})": c.id for c in customers}
            self.customer_combo.configure(values=list(self.customers_map.keys()))
        finally:
            session.close()

    def load_products(self):
        session = SessionLocal()
        try:
            repo = ProductRepository(session)
            products = repo.get_all()
            self.products_map = {f"{p.code} - {p.name}": p.id for p in products}
            self.product_combo.configure(values=list(self.products_map.keys()))
        finally:
            session.close()

    def on_customer_change(self, choice):
        # Recalculate margins if customer changes
        if self.line_items:
            self.recalculate_all()

    def get_selected_customer_id(self):
        choice = self.customer_var.get()
        return self.customers_map.get(choice)

    def get_selected_product_id(self):
        choice = self.product_var.get()
        return self.products_map.get(choice)

    def add_item(self):
        customer_id = self.get_selected_customer_id()
        product_id = self.get_selected_product_id()
        
        if not customer_id:
            messagebox.showwarning("Warning", "Please select a customer first.")
            return
        if not product_id:
            messagebox.showwarning("Warning", "Please select a product.")
            return
            
        try:
            qty = int(self.qty_entry.get())
            if qty <= 0:
                raise ValueError
        except ValueError:
            messagebox.showwarning("Warning", "Quantity must be a positive integer.")
            return

        # Calculate Item
        session = SessionLocal()
        try:
            prod_repo = ProductRepository(session)
            margin_repo = MarginRepository(session)
            cust_repo = CustomerRepository(session)
            tax_repo = TaxRepository(session)
            
            margin_resolver = MarginResolver(margin_repo, cust_repo)
            tax_engine = TaxEngine(tax_repo)
            pricing_engine = PricingEngine(prod_repo, margin_resolver, tax_engine)
            
            line_item = pricing_engine.calculate_line_item(product_id, customer_id, qty)
            self.line_items.append(line_item)
            self.update_ui()
            
        except Exception as e:
            messagebox.showerror("Error", str(e))
        finally:
            session.close()

    def on_remove_item(self, event):
        selected_item = self.tree.selection()
        if not selected_item:
            return
        
        if messagebox.askyesno("Confirm", "Remove selected item?"):
            # Find index
            item_id = selected_item[0]
            index = self.tree.index(item_id)
            del self.line_items[index]
            self.update_ui()

    def recalculate_all(self):
        # Re-run calculation for all items (e.g. if customer changes)
        customer_id = self.get_selected_customer_id()
        if not customer_id:
            return

        session = SessionLocal()
        try:
            prod_repo = ProductRepository(session)
            margin_repo = MarginRepository(session)
            cust_repo = CustomerRepository(session)
            tax_repo = TaxRepository(session)
            
            margin_resolver = MarginResolver(margin_repo, cust_repo)
            tax_engine = TaxEngine(tax_repo)
            pricing_engine = PricingEngine(prod_repo, margin_resolver, tax_engine)
            
            new_items = []
            for item in self.line_items:
                new_item = pricing_engine.calculate_line_item(item['product_id'], customer_id, item['quantity'])
                new_items.append(new_item)
            
            self.line_items = new_items
            self.update_ui()
        finally:
            session.close()

    def update_ui(self):
        # Update Table
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        for item in self.line_items:
            self.tree.insert('', 'end', values=(
                item['product_code'],
                item['product_name'],
                item['quantity'],
                f"${item['line_base']:.2f}",
                f"${item['margin_amount']:.2f}",
                f"${item['tax_amount']:.2f}",
                f"${item['final_total']:.2f}"
            ))
            
        # Update Totals
        session = SessionLocal()
        try:
            pricing_engine = PricingEngine(None, None, None) # Helper only
            self.totals = pricing_engine.calculate_transaction_totals(self.line_items)
            
            self.lbl_base.configure(text=f"${self.totals['total_base']:,.2f}")
            self.lbl_margin.configure(text=f"${self.totals['total_margin']:,.2f}")
            self.lbl_tax.configure(text=f"${self.totals['total_tax']:,.2f}")
            self.lbl_total.configure(text=f"${self.totals['grand_total']:,.2f}")
            
            # Aggregate Tax Breakdown
            tax_breakdown = {}
            for item in self.line_items:
                for tax in item['tax_breakdown']:
                    name = tax['tax_name']
                    amount = tax['amount']
                    tax_breakdown[name] = tax_breakdown.get(name, 0.0) + amount
            
            tooltip_lines = ["Tax Breakdown:"]
            for name, amount in tax_breakdown.items():
                tooltip_lines.append(f"{name}: ${amount:,.2f}")
            
            # Re-bind tooltip with new text
            self.lbl_tax.unbind("<Enter>")
            self.lbl_tax.unbind("<Leave>")
            ToolTip(self.lbl_tax, "\n".join(tooltip_lines))
            
        finally:
            session.close()

    def clear_all(self):
        self.line_items = []
        self.update_ui()
        self.customer_var.set("")
        self.product_var.set("")
        self.qty_entry.delete(0, 'end')
        self.qty_entry.insert(0, "1")

    def open_file(self, filepath):
        if sys.platform == "win32":
            os.startfile(filepath)
        else:
            opener = "open" if sys.platform == "darwin" else "xdg-open"
            subprocess.call([opener, filepath])

    def generate_quotation(self):
        customer_id = self.get_selected_customer_id()
        if not customer_id:
            messagebox.showwarning("Warning", "Please select a customer first.")
            return
        if not self.line_items:
            messagebox.showwarning("Warning", "Please add items to the transaction.")
            return

        session = SessionLocal()
        try:
            # Create a temporary transaction object for the report
            class TempTransaction:
                def __init__(self, id, totals):
                    self.id = "DRAFT"
                    self.total_base = totals['total_base']
                    self.total_margin = totals['total_margin']
                    self.total_tax = totals['total_tax']
                    self.grand_total = totals['grand_total']

            cust_repo = CustomerRepository(session)
            customer = cust_repo.get_by_id(customer_id)
            
            transaction = TempTransaction("DRAFT", self.totals)
            
            filepath = self.report_service.generate_quotation(transaction, customer, self.line_items)
            
            if messagebox.askyesno("Success", f"Quotation generated successfully at:\n{filepath}\n\nDo you want to open it?"):
                self.open_file(filepath)
                
        except Exception as e:
            messagebox.showerror("Error", f"Failed to generate quotation: {str(e)}")
        finally:
            session.close()

    def generate_proforma(self):
        customer_id = self.get_selected_customer_id()
        if not customer_id:
            messagebox.showwarning("Warning", "Please select a customer first.")
            return
        if not self.line_items:
            messagebox.showwarning("Warning", "Please add items to the transaction.")
            return

        session = SessionLocal()
        try:
            # Create a temporary transaction object for the report
            class TempTransaction:
                def __init__(self, id, totals):
                    self.id = "DRAFT"
                    self.total_base = totals['total_base']
                    self.total_margin = totals['total_margin']
                    self.total_tax = totals['total_tax']
                    self.grand_total = totals['grand_total']

            cust_repo = CustomerRepository(session)
            customer = cust_repo.get_by_id(customer_id)
            
            transaction = TempTransaction("DRAFT", self.totals)
            
            filepath = self.report_service.generate_proforma_invoice(transaction, customer, self.line_items)
            
            if messagebox.askyesno("Success", f"Proforma Invoice generated successfully at:\n{filepath}\n\nDo you want to open it?"):
                self.open_file(filepath)
                
        except Exception as e:
            messagebox.showerror("Error", f"Failed to generate proforma invoice: {str(e)}")
        finally:
            session.close()

    def save_transaction(self):
        customer_id = self.get_selected_customer_id()
        errors = ValidationService.validate_transaction(customer_id, self.line_items)
        
        if errors:
            messagebox.showerror("Validation Error", "\n".join(errors))
            return
            
        session = SessionLocal()
        try:
            repo = TransactionRepository(session)
            repo.create_transaction(customer_id, self.line_items, self.totals)
            
            messagebox.showinfo("Success", "Transaction saved successfully!")
            self.clear_all()
        except Exception as e:
            messagebox.showerror("Error", str(e))
        finally:
            session.close()
