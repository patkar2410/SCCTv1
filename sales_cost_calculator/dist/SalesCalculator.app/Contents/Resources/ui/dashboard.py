import customtkinter as ctk
from database.db_engine import SessionLocal
from repositories.transaction_repo import TransactionRepository
from repositories.product_repo import ProductRepository
from repositories.customer_repo import CustomerRepository

class DashboardView(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent, corner_radius=0, fg_color="transparent")
        self.parent = parent
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)
        self.grid_columnconfigure(2, weight=1)
        
        self.create_widgets()
        
    def create_widgets(self):
        # Header
        self.header = ctk.CTkLabel(self, text="Dashboard", font=ctk.CTkFont(size=24, weight="bold"))
        self.header.grid(row=0, column=0, columnspan=3, padx=20, pady=20, sticky="w")
        
        # Metrics Cards
        self.card_transactions = self.create_metric_card("Total Transactions", "0", 1, 0)
        self.card_revenue = self.create_metric_card("Total Revenue", "$0.00", 1, 1)
        self.card_customers = self.create_metric_card("Active Customers", "0", 1, 2)
        
        # Recent Activity
        self.activity_label = ctk.CTkLabel(self, text="Recent Transactions", font=ctk.CTkFont(size=18, weight="bold"))
        self.activity_label.grid(row=2, column=0, columnspan=3, padx=20, pady=(30, 10), sticky="w")
        
        self.activity_frame = ctk.CTkScrollableFrame(self, label_text="History")
        self.activity_frame.grid(row=3, column=0, columnspan=3, padx=20, pady=10, sticky="nsew")
        self.grid_rowconfigure(3, weight=1)
        
    def create_metric_card(self, title, value, row, col):
        card = ctk.CTkFrame(self)
        card.grid(row=row, column=col, padx=10, pady=10, sticky="ew")
        
        title_label = ctk.CTkLabel(card, text=title, font=ctk.CTkFont(size=14))
        title_label.pack(padx=10, pady=(10, 0), anchor="w")
        
        value_label = ctk.CTkLabel(card, text=value, font=ctk.CTkFont(size=24, weight="bold"))
        value_label.pack(padx=10, pady=(5, 10), anchor="w")
        
        return value_label
        
    def refresh(self):
        session = SessionLocal()
        try:
            trans_repo = TransactionRepository(session)
            prod_repo = ProductRepository(session)
            cust_repo = CustomerRepository(session)
            
            transactions = trans_repo.get_all()
            total_revenue = sum(t.grand_total for t in transactions)
            
            customers = cust_repo.get_all()
            
            self.card_transactions.configure(text=str(len(transactions)))
            self.card_revenue.configure(text=f"${total_revenue:,.2f}")
            self.card_customers.configure(text=str(len(customers)))
            
            # Update recent activity
            for widget in self.activity_frame.winfo_children():
                widget.destroy()
                
            recent_trans = trans_repo.get_recent(10)
            for t in recent_trans:
                text = f"ID: {t.id} | Customer: {t.customer.name} | Total: ${t.grand_total:,.2f} | Date: {t.created_at.strftime('%Y-%m-%d %H:%M')}"
                label = ctk.CTkLabel(self.activity_frame, text=text, anchor="w")
                label.pack(fill="x", padx=5, pady=2)
                
        finally:
            session.close()
