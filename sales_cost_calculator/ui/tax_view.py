import customtkinter as ctk
from tkinter import messagebox, ttk
from database.db_engine import SessionLocal
from repositories.tax_repo import TaxRepository
from services.validation_service import ValidationService

class TaxView(ctk.CTkFrame):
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
        
        self.header_label = ctk.CTkLabel(self.header_frame, text="Tax Rules Management", font=ctk.CTkFont(size=24, weight="bold"))
        self.header_label.pack(side="left")
        
        self.add_btn = ctk.CTkButton(self.header_frame, text="Add Tax Rule", command=self.open_add_dialog)
        self.add_btn.pack(side="right")
        
        # Treeview
        self.tree_frame = ctk.CTkFrame(self)
        self.tree_frame.grid(row=1, column=0, sticky="nsew", padx=20, pady=(0, 20))
        
        columns = ('id', 'name', 'type', 'value', 'apply_on', 'sequence', 'active')
        self.tree = ttk.Treeview(self.tree_frame, columns=columns, show='headings')
        
        self.tree.heading('id', text='ID')
        self.tree.heading('name', text='Tax Name')
        self.tree.heading('type', text='Type')
        self.tree.heading('value', text='Value')
        self.tree.heading('apply_on', text='Apply On')
        self.tree.heading('sequence', text='Seq')
        self.tree.heading('active', text='Active')
        
        self.tree.column('id', width=50)
        self.tree.column('sequence', width=50)
        self.tree.column('active', width=80)
        
        self.tree.pack(fill="both", expand=True)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(self.tree_frame, orient="vertical", command=self.tree.yview)
        scrollbar.pack(side="right", fill="y")
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.bind("<Double-1>", self.on_double_click)

    def refresh(self):
        self.load_taxes()

    def load_taxes(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        session = SessionLocal()
        try:
            repo = TaxRepository(session)
            taxes = repo.get_all()
            
            for t in taxes:
                val_display = f"{t.tax_value}%" if t.tax_type == 'percentage' else f"${t.tax_value}"
                self.tree.insert('', 'end', values=(
                    t.id, t.tax_name, t.tax_type, val_display, t.apply_on, t.sequence_order, t.active
                ))
        finally:
            session.close()

    def open_add_dialog(self):
        TaxDialog(self, "Add Tax Rule")

    def on_double_click(self, event):
        item = self.tree.selection()[0]
        values = self.tree.item(item, "values")
        tax_id = values[0]
        TaxDialog(self, "Edit Tax Rule", tax_id)


class TaxDialog(ctk.CTkToplevel):
    def __init__(self, parent, title, tax_id=None):
        super().__init__(parent)
        self.title(title)
        self.geometry("400x500")
        self.parent = parent
        self.tax_id = tax_id
        
        self.create_widgets()
        if tax_id:
            self.load_data()
            
    def create_widgets(self):
        self.grid_columnconfigure(1, weight=1)
        
        ctk.CTkLabel(self, text="Tax Name:").grid(row=0, column=0, padx=10, pady=10, sticky="w")
        self.name_entry = ctk.CTkEntry(self)
        self.name_entry.grid(row=0, column=1, padx=10, pady=10, sticky="ew")
        
        ctk.CTkLabel(self, text="Tax Type:").grid(row=1, column=0, padx=10, pady=10, sticky="w")
        self.type_var = ctk.StringVar(value="percentage")
        self.type_combo = ctk.CTkComboBox(self, values=["percentage", "fixed"], variable=self.type_var)
        self.type_combo.grid(row=1, column=1, padx=10, pady=10, sticky="ew")
        
        ctk.CTkLabel(self, text="Value:").grid(row=2, column=0, padx=10, pady=10, sticky="w")
        self.value_entry = ctk.CTkEntry(self)
        self.value_entry.grid(row=2, column=1, padx=10, pady=10, sticky="ew")
        
        ctk.CTkLabel(self, text="Apply On:").grid(row=3, column=0, padx=10, pady=10, sticky="w")
        self.apply_var = ctk.StringVar(value="base")
        self.apply_combo = ctk.CTkComboBox(self, values=["base", "selling", "cumulative"], variable=self.apply_var)
        self.apply_combo.grid(row=3, column=1, padx=10, pady=10, sticky="ew")
        
        ctk.CTkLabel(self, text="Sequence:").grid(row=4, column=0, padx=10, pady=10, sticky="w")
        self.seq_entry = ctk.CTkEntry(self)
        self.seq_entry.grid(row=4, column=1, padx=10, pady=10, sticky="ew")
        
        ctk.CTkLabel(self, text="Active:").grid(row=5, column=0, padx=10, pady=10, sticky="w")
        self.active_var = ctk.BooleanVar(value=True)
        self.active_check = ctk.CTkCheckBox(self, text="Is Active", variable=self.active_var)
        self.active_check.grid(row=5, column=1, padx=10, pady=10, sticky="w")
        
        self.save_btn = ctk.CTkButton(self, text="Save", command=self.save)
        self.save_btn.grid(row=6, column=0, columnspan=2, padx=10, pady=20)
        
    def load_data(self):
        session = SessionLocal()
        try:
            repo = TaxRepository(session)
            tax = repo.get_by_id(self.tax_id)
            if tax:
                self.name_entry.insert(0, tax.tax_name)
                self.type_var.set(tax.tax_type)
                self.value_entry.insert(0, str(tax.tax_value))
                self.apply_var.set(tax.apply_on)
                self.seq_entry.insert(0, str(tax.sequence_order))
                self.active_var.set(tax.active)
        finally:
            session.close()

    def save(self):
        data = {
            'tax_name': self.name_entry.get(),
            'tax_type': self.type_var.get(),
            'tax_value': self.value_entry.get(),
            'apply_on': self.apply_var.get(),
            'sequence_order': self.seq_entry.get() if self.seq_entry.get() else 1,
            'active': self.active_var.get()
        }
        
        errors = ValidationService.validate_tax_rule(data)
        if errors:
            messagebox.showerror("Validation Error", "\n".join(errors))
            return
            
        data['tax_value'] = float(data['tax_value'])
        data['sequence_order'] = int(data['sequence_order'])
        
        session = SessionLocal()
        try:
            repo = TaxRepository(session)
            if self.tax_id:
                repo.update(int(self.tax_id), data)
            else:
                repo.create(data)
            
            self.parent.refresh()
            self.destroy()
        except Exception as e:
            messagebox.showerror("Error", str(e))
        finally:
            session.close()
