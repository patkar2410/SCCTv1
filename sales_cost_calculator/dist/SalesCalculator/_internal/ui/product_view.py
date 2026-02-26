import customtkinter as ctk
from tkinter import messagebox, ttk
from database.db_engine import SessionLocal
from repositories.product_repo import ProductRepository
from repositories.margin_repo import MarginRepository
from services.validation_service import ValidationService

class ProductView(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent, corner_radius=0, fg_color="transparent")
        self.parent = parent
        
        # Grid layout
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)
        
        self.create_widgets()
        
    def create_widgets(self):
        # Header
        self.header_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.header_frame.grid(row=0, column=0, sticky="ew", padx=20, pady=20)
        
        self.header_label = ctk.CTkLabel(self.header_frame, text="Product Management", font=ctk.CTkFont(size=24, weight="bold"))
        self.header_label.pack(side="left")
        
        self.add_btn = ctk.CTkButton(self.header_frame, text="Add Product", command=self.open_add_dialog)
        self.add_btn.pack(side="right")
        
        # Search
        self.search_entry = ctk.CTkEntry(self.header_frame, placeholder_text="Search product...")
        self.search_entry.pack(side="right", padx=10)
        self.search_btn = ctk.CTkButton(self.header_frame, text="Search", width=60, command=self.search_products)
        self.search_btn.pack(side="right")

        # Treeview (using ttk because CustomTkinter doesn't have a grid/table widget yet)
        self.tree_frame = ctk.CTkFrame(self)
        self.tree_frame.grid(row=1, column=0, sticky="nsew", padx=20, pady=(0, 20))
        
        columns = ('id', 'code', 'name', 'base_cost', 'category', 'status', 'margin')
        self.tree = ttk.Treeview(self.tree_frame, columns=columns, show='headings')
        
        self.tree.heading('id', text='ID')
        self.tree.heading('code', text='Code')
        self.tree.heading('name', text='Name')
        self.tree.heading('base_cost', text='Base Cost')
        self.tree.heading('category', text='Category')
        self.tree.heading('status', text='Status')
        self.tree.heading('margin', text='Specific Margin (%)')
        
        self.tree.column('id', width=50)
        self.tree.column('code', width=100)
        self.tree.column('name', width=200)
        
        self.tree.pack(fill="both", expand=True)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(self.tree_frame, orient="vertical", command=self.tree.yview)
        scrollbar.pack(side="right", fill="y")
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        # Bind double click to edit
        self.tree.bind("<Double-1>", self.on_double_click)

    def refresh(self):
        self.load_products()

    def load_products(self, query=None):
        # Clear tree
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        session = SessionLocal()
        try:
            repo = ProductRepository(session)
            margin_repo = MarginRepository(session)
            
            if query:
                products = repo.search(query)
            else:
                products = repo.get_all()
                
            for p in products:
                margin = margin_repo.get_product_margin(p.id)
                margin_val = f"{margin.margin_percent}%" if margin else "-"
                
                self.tree.insert('', 'end', values=(
                    p.id, p.code, p.name, f"${p.base_cost:.2f}", p.category, p.status, margin_val
                ))
        finally:
            session.close()

    def search_products(self):
        query = self.search_entry.get()
        self.load_products(query)

    def open_add_dialog(self):
        ProductDialog(self, "Add Product")

    def on_double_click(self, event):
        item = self.tree.selection()[0]
        values = self.tree.item(item, "values")
        product_id = values[0]
        ProductDialog(self, "Edit Product", product_id)


class ProductDialog(ctk.CTkToplevel):
    def __init__(self, parent, title, product_id=None):
        super().__init__(parent)
        self.title(title)
        self.geometry("400x500")
        self.parent = parent
        self.product_id = product_id
        
        self.create_widgets()
        if product_id:
            self.load_data()
            
    def create_widgets(self):
        self.grid_columnconfigure(1, weight=1)
        
        # Fields
        ctk.CTkLabel(self, text="Code:").grid(row=0, column=0, padx=10, pady=10, sticky="w")
        self.code_entry = ctk.CTkEntry(self)
        self.code_entry.grid(row=0, column=1, padx=10, pady=10, sticky="ew")
        
        ctk.CTkLabel(self, text="Name:").grid(row=1, column=0, padx=10, pady=10, sticky="w")
        self.name_entry = ctk.CTkEntry(self)
        self.name_entry.grid(row=1, column=1, padx=10, pady=10, sticky="ew")
        
        ctk.CTkLabel(self, text="Base Cost:").grid(row=2, column=0, padx=10, pady=10, sticky="w")
        self.cost_entry = ctk.CTkEntry(self)
        self.cost_entry.grid(row=2, column=1, padx=10, pady=10, sticky="ew")
        
        ctk.CTkLabel(self, text="Category:").grid(row=3, column=0, padx=10, pady=10, sticky="w")
        self.cat_entry = ctk.CTkEntry(self)
        self.cat_entry.grid(row=3, column=1, padx=10, pady=10, sticky="ew")
        
        ctk.CTkLabel(self, text="Status:").grid(row=4, column=0, padx=10, pady=10, sticky="w")
        self.status_var = ctk.StringVar(value="active")
        self.status_combo = ctk.CTkComboBox(self, values=["active", "inactive"], variable=self.status_var)
        self.status_combo.grid(row=4, column=1, padx=10, pady=10, sticky="ew")
        
        ctk.CTkLabel(self, text="Specific Margin (%):").grid(row=5, column=0, padx=10, pady=10, sticky="w")
        self.margin_entry = ctk.CTkEntry(self, placeholder_text="Optional")
        self.margin_entry.grid(row=5, column=1, padx=10, pady=10, sticky="ew")
        
        # Buttons
        self.save_btn = ctk.CTkButton(self, text="Save", command=self.save)
        self.save_btn.grid(row=6, column=0, columnspan=2, padx=10, pady=20)
        
    def load_data(self):
        session = SessionLocal()
        try:
            repo = ProductRepository(session)
            margin_repo = MarginRepository(session)
            product = repo.get_by_id(self.product_id)
            if product:
                self.code_entry.insert(0, product.code)
                self.name_entry.insert(0, product.name)
                self.cost_entry.insert(0, str(product.base_cost))
                if product.category:
                    self.cat_entry.insert(0, product.category)
                self.status_var.set(product.status)
                
                margin = margin_repo.get_product_margin(product.id)
                if margin:
                    self.margin_entry.insert(0, str(margin.margin_percent))
        finally:
            session.close()

    def save(self):
        data = {
            'code': self.code_entry.get(),
            'name': self.name_entry.get(),
            'base_cost': self.cost_entry.get(),
            'category': self.cat_entry.get(),
            'status': self.status_var.get()
        }
        
        errors = ValidationService.validate_product(data)
        if errors:
            messagebox.showerror("Validation Error", "\n".join(errors))
            return
            
        # Convert types
        data['base_cost'] = float(data['base_cost'])
        
        session = SessionLocal()
        try:
            repo = ProductRepository(session)
            margin_repo = MarginRepository(session)
            
            if self.product_id:
                product = repo.update(int(self.product_id), data)
            else:
                # Check duplicate code
                if repo.get_by_code(data['code']):
                    messagebox.showerror("Error", "Product code already exists.")
                    return
                product = repo.create(data)
            
            # Handle margin
            margin_val = self.margin_entry.get()
            if margin_val:
                try:
                    m_percent = float(margin_val)
                    if 0 <= m_percent <= 100:
                        margin_repo.create_or_update('product', product.id, m_percent)
                    else:
                        messagebox.showwarning("Warning", "Margin must be between 0 and 100. Margin not saved.")
                except ValueError:
                     messagebox.showwarning("Warning", "Invalid margin format. Margin not saved.")
            
            self.parent.refresh()
            self.destroy()
        except Exception as e:
            messagebox.showerror("Error", str(e))
        finally:
            session.close()
