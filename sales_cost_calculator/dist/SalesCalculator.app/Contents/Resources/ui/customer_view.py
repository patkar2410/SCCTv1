import customtkinter as ctk
from tkinter import messagebox, ttk
from database.db_engine import SessionLocal
from repositories.customer_repo import CustomerRepository
from repositories.margin_repo import MarginRepository
from services.validation_service import ValidationService

class CustomerView(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent, corner_radius=0, fg_color="transparent")
        self.parent = parent
        
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)
        
        self.create_widgets()
        
    def create_widgets(self):
        # Header
        self.header_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.header_frame.grid(row=0, column=0, sticky="ew", padx=20, pady=20)
        
        self.header_label = ctk.CTkLabel(self.header_frame, text="Customer Management", font=ctk.CTkFont(size=24, weight="bold"))
        self.header_label.pack(side="left")
        
        self.add_btn = ctk.CTkButton(self.header_frame, text="Add Customer", command=self.open_add_dialog)
        self.add_btn.pack(side="right")
        
        # Search
        self.search_entry = ctk.CTkEntry(self.header_frame, placeholder_text="Search customer...")
        self.search_entry.pack(side="right", padx=10)
        self.search_btn = ctk.CTkButton(self.header_frame, text="Search", width=60, command=self.search_customers)
        self.search_btn.pack(side="right")

        # Treeview
        self.tree_frame = ctk.CTkFrame(self)
        self.tree_frame.grid(row=1, column=0, sticky="nsew", padx=20, pady=(0, 20))
        
        columns = ('id', 'name', 'region', 'default_margin', 'status', 'specific_margin')
        self.tree = ttk.Treeview(self.tree_frame, columns=columns, show='headings')
        
        self.tree.heading('id', text='ID')
        self.tree.heading('name', text='Name')
        self.tree.heading('region', text='Region')
        self.tree.heading('default_margin', text='Default Margin (%)')
        self.tree.heading('status', text='Status')
        self.tree.heading('specific_margin', text='Specific Margin Override (%)')
        
        self.tree.column('id', width=50)
        self.tree.column('name', width=200)
        
        self.tree.pack(fill="both", expand=True)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(self.tree_frame, orient="vertical", command=self.tree.yview)
        scrollbar.pack(side="right", fill="y")
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.bind("<Double-1>", self.on_double_click)

    def refresh(self):
        self.load_customers()

    def load_customers(self, query=None):
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        session = SessionLocal()
        try:
            repo = CustomerRepository(session)
            margin_repo = MarginRepository(session)
            
            if query:
                customers = repo.search(query)
            else:
                customers = repo.get_all()
                
            for c in customers:
                margin = margin_repo.get_customer_margin(c.id)
                margin_val = f"{margin.margin_percent}%" if margin else "-"
                
                self.tree.insert('', 'end', values=(
                    c.id, c.name, c.region, f"{c.default_margin}%", c.status, margin_val
                ))
        finally:
            session.close()

    def search_customers(self):
        query = self.search_entry.get()
        self.load_customers(query)

    def open_add_dialog(self):
        CustomerDialog(self, "Add Customer")

    def on_double_click(self, event):
        item = self.tree.selection()[0]
        values = self.tree.item(item, "values")
        customer_id = values[0]
        CustomerDialog(self, "Edit Customer", customer_id)


class CustomerDialog(ctk.CTkToplevel):
    def __init__(self, parent, title, customer_id=None):
        super().__init__(parent)
        self.title(title)
        self.geometry("400x450")
        self.parent = parent
        self.customer_id = customer_id
        
        self.create_widgets()
        if customer_id:
            self.load_data()
            
    def create_widgets(self):
        self.grid_columnconfigure(1, weight=1)
        
        ctk.CTkLabel(self, text="Name:").grid(row=0, column=0, padx=10, pady=10, sticky="w")
        self.name_entry = ctk.CTkEntry(self)
        self.name_entry.grid(row=0, column=1, padx=10, pady=10, sticky="ew")
        
        ctk.CTkLabel(self, text="Region:").grid(row=1, column=0, padx=10, pady=10, sticky="w")
        self.region_entry = ctk.CTkEntry(self)
        self.region_entry.grid(row=1, column=1, padx=10, pady=10, sticky="ew")
        
        ctk.CTkLabel(self, text="Default Margin (%):").grid(row=2, column=0, padx=10, pady=10, sticky="w")
        self.def_margin_entry = ctk.CTkEntry(self)
        self.def_margin_entry.grid(row=2, column=1, padx=10, pady=10, sticky="ew")
        
        ctk.CTkLabel(self, text="Status:").grid(row=3, column=0, padx=10, pady=10, sticky="w")
        self.status_var = ctk.StringVar(value="active")
        self.status_combo = ctk.CTkComboBox(self, values=["active", "inactive"], variable=self.status_var)
        self.status_combo.grid(row=3, column=1, padx=10, pady=10, sticky="ew")
        
        ctk.CTkLabel(self, text="Specific Margin Override (%):").grid(row=4, column=0, padx=10, pady=10, sticky="w")
        self.spec_margin_entry = ctk.CTkEntry(self, placeholder_text="Optional")
        self.spec_margin_entry.grid(row=4, column=1, padx=10, pady=10, sticky="ew")
        
        self.save_btn = ctk.CTkButton(self, text="Save", command=self.save)
        self.save_btn.grid(row=5, column=0, columnspan=2, padx=10, pady=20)
        
    def load_data(self):
        session = SessionLocal()
        try:
            repo = CustomerRepository(session)
            margin_repo = MarginRepository(session)
            customer = repo.get_by_id(self.customer_id)
            if customer:
                self.name_entry.insert(0, customer.name)
                if customer.region:
                    self.region_entry.insert(0, customer.region)
                self.def_margin_entry.insert(0, str(customer.default_margin))
                self.status_var.set(customer.status)
                
                margin = margin_repo.get_customer_margin(customer.id)
                if margin:
                    self.spec_margin_entry.insert(0, str(margin.margin_percent))
        finally:
            session.close()

    def save(self):
        data = {
            'name': self.name_entry.get(),
            'region': self.region_entry.get(),
            'default_margin': self.def_margin_entry.get(),
            'status': self.status_var.get()
        }
        
        errors = ValidationService.validate_customer(data)
        if errors:
            messagebox.showerror("Validation Error", "\n".join(errors))
            return
            
        data['default_margin'] = float(data['default_margin'])
        
        session = SessionLocal()
        try:
            repo = CustomerRepository(session)
            margin_repo = MarginRepository(session)
            
            if self.customer_id:
                customer = repo.update(int(self.customer_id), data)
            else:
                customer = repo.create(data)
            
            margin_val = self.spec_margin_entry.get()
            if margin_val:
                try:
                    m_percent = float(margin_val)
                    if 0 <= m_percent <= 100:
                        margin_repo.create_or_update('customer', customer.id, m_percent)
                    else:
                        messagebox.showwarning("Warning", "Specific margin must be between 0 and 100.")
                except ValueError:
                     messagebox.showwarning("Warning", "Invalid specific margin format.")
            
            self.parent.refresh()
            self.destroy()
        except Exception as e:
            messagebox.showerror("Error", str(e))
        finally:
            session.close()
