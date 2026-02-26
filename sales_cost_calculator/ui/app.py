import customtkinter as ctk
from ui.dashboard import DashboardView
from ui.product_view import ProductView
from ui.customer_view import CustomerView
from ui.tax_view import TaxView
from ui.transaction_view import TransactionView
from ui.settings_view import SettingsView
from config.settings import APP_NAME, APP_VERSION, APP_THEME, APP_COLOR_THEME
from utils.logger import setup_logger

logger = setup_logger(__name__)

class App(ctk.CTk):
    def __init__(self):
        super().__init__()

        # Configuration
        self.title(f"{APP_NAME} v{APP_VERSION}")
        self.geometry("1380x900")
        ctk.set_appearance_mode(APP_THEME)
        ctk.set_default_color_theme(APP_COLOR_THEME)

        # Layout configuration
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)

        # Create Navigation Frame
        self.navigation_frame = ctk.CTkFrame(self, corner_radius=0)
        self.navigation_frame.grid(row=0, column=0, sticky="nsew")
        self.navigation_frame.grid_rowconfigure(7, weight=1)  # Adjusted weight row

        self.logo_label = ctk.CTkLabel(self.navigation_frame, text=APP_NAME,
                                       font=ctk.CTkFont(size=20, weight="bold"))
        self.logo_label.grid(row=0, column=0, padx=20, pady=20)

        # Navigation Buttons
        self.nav_buttons = {}
        self.create_nav_button("Dashboard", self.show_dashboard, 1)
        self.create_nav_button("Products", self.show_products, 2)
        self.create_nav_button("Customers", self.show_customers, 3)
        self.create_nav_button("Tax Rules", self.show_tax_rules, 4)
        self.create_nav_button("New Transaction", self.show_transactions, 5)
        self.create_nav_button("Settings", self.show_settings, 6) # Added Settings button

        # Views
        self.views = {}
        self.current_view = None
        
        # Initialize views (lazy loading could be implemented here)
        self.views['dashboard'] = DashboardView(self)
        self.views['products'] = ProductView(self)
        self.views['customers'] = CustomerView(self)
        self.views['tax_rules'] = TaxView(self)
        self.views['transactions'] = TransactionView(self)
        self.views['settings'] = SettingsView(self) # Initialize SettingsView

        # Select default view
        self.select_frame_by_name("Dashboard")

    def create_nav_button(self, text, command, row):
        btn = ctk.CTkButton(self.navigation_frame, corner_radius=0, height=40, border_spacing=10, text=text,
                            fg_color="transparent", text_color=("gray10", "gray90"), hover_color=("gray70", "gray30"),
                            anchor="w", command=lambda n=text: self.select_frame_by_name(n))
        btn.grid(row=row, column=0, sticky="ew")
        self.nav_buttons[text] = btn

    def select_frame_by_name(self, name):
        # Update button colors
        for btn_name, btn in self.nav_buttons.items():
            if btn_name == name:
                btn.configure(fg_color=("gray75", "gray25"))
            else:
                btn.configure(fg_color="transparent")

        # Show selected view
        if self.current_view:
            self.current_view.grid_forget()

        if name == "Dashboard":
            self.current_view = self.views['dashboard']
        elif name == "Products":
            self.current_view = self.views['products']
        elif name == "Customers":
            self.current_view = self.views['customers']
        elif name == "Tax Rules":
            self.current_view = self.views['tax_rules']
        elif name == "New Transaction":
            self.current_view = self.views['transactions']
        elif name == "Settings":
            self.current_view = self.views['settings']

        if self.current_view:
            self.current_view.grid(row=0, column=1, sticky="nsew")
            if hasattr(self.current_view, 'refresh'):
                self.current_view.refresh()

    def show_dashboard(self):
        self.select_frame_by_name("Dashboard")

    def show_products(self):
        self.select_frame_by_name("Products")

    def show_customers(self):
        self.select_frame_by_name("Customers")

    def show_tax_rules(self):
        self.select_frame_by_name("Tax Rules")

    def show_transactions(self):
        self.select_frame_by_name("New Transaction")

    def show_settings(self):
        self.select_frame_by_name("Settings")
