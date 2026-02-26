import customtkinter as ctk
from tkinter import messagebox
import config.settings as settings

class SettingsView(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent, corner_radius=0, fg_color="transparent")
        self.parent = parent
        
        # Grid layout
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)
        
        # Main Scrollable Frame
        self.scroll_frame = ctk.CTkScrollableFrame(self, label_text="Settings & Configuration")
        self.scroll_frame.grid(row=0, column=0, sticky="nsew", padx=20, pady=20)
        self.scroll_frame.grid_columnconfigure(1, weight=1)
        
        self.create_widgets()
        self.load_current_settings()

    def create_widgets(self):
        row = 0
        
        # --- Application Settings ---
        ctk.CTkLabel(self.scroll_frame, text="Application Settings", font=ctk.CTkFont(size=16, weight="bold")).grid(row=row, column=0, columnspan=2, sticky="w", pady=(10, 10))
        row += 1
        
        # Theme
        ctk.CTkLabel(self.scroll_frame, text="Appearance Mode:").grid(row=row, column=0, sticky="w", padx=10, pady=5)
        self.theme_var = ctk.StringVar(value="System")
        self.theme_combo = ctk.CTkOptionMenu(self.scroll_frame, variable=self.theme_var, values=["System", "Light", "Dark"])
        self.theme_combo.grid(row=row, column=1, sticky="ew", padx=10, pady=5)
        row += 1
        
        # Color Theme
        ctk.CTkLabel(self.scroll_frame, text="Color Theme:").grid(row=row, column=0, sticky="w", padx=10, pady=5)
        self.color_theme_var = ctk.StringVar(value="blue")
        self.color_theme_combo = ctk.CTkOptionMenu(self.scroll_frame, variable=self.color_theme_var, values=["blue", "green", "dark-blue"])
        self.color_theme_combo.grid(row=row, column=1, sticky="ew", padx=10, pady=5)
        row += 1
        
        # Separator
        row += 1
        ctk.CTkFrame(self.scroll_frame, height=2, fg_color="gray50").grid(row=row, column=0, columnspan=2, sticky="ew", pady=20)
        row += 1
        
        # --- Branding Settings ---
        ctk.CTkLabel(self.scroll_frame, text="Report Branding", font=ctk.CTkFont(size=16, weight="bold")).grid(row=row, column=0, columnspan=2, sticky="w", pady=(0, 10))
        row += 1
        
        # Company Name
        ctk.CTkLabel(self.scroll_frame, text="Company Name:").grid(row=row, column=0, sticky="w", padx=10, pady=5)
        self.company_name_entry = ctk.CTkEntry(self.scroll_frame)
        self.company_name_entry.grid(row=row, column=1, sticky="ew", padx=10, pady=5)
        row += 1
        
        # Company Address
        ctk.CTkLabel(self.scroll_frame, text="Address:").grid(row=row, column=0, sticky="nw", padx=10, pady=5)
        self.company_address_entry = ctk.CTkTextbox(self.scroll_frame, height=80)
        self.company_address_entry.grid(row=row, column=1, sticky="ew", padx=10, pady=5)
        row += 1
        
        # Phone
        ctk.CTkLabel(self.scroll_frame, text="Phone:").grid(row=row, column=0, sticky="w", padx=10, pady=5)
        self.company_phone_entry = ctk.CTkEntry(self.scroll_frame)
        self.company_phone_entry.grid(row=row, column=1, sticky="ew", padx=10, pady=5)
        row += 1
        
        # Email
        ctk.CTkLabel(self.scroll_frame, text="Email:").grid(row=row, column=0, sticky="w", padx=10, pady=5)
        self.company_email_entry = ctk.CTkEntry(self.scroll_frame)
        self.company_email_entry.grid(row=row, column=1, sticky="ew", padx=10, pady=5)
        row += 1
        
        # Website
        ctk.CTkLabel(self.scroll_frame, text="Website:").grid(row=row, column=0, sticky="w", padx=10, pady=5)
        self.company_website_entry = ctk.CTkEntry(self.scroll_frame)
        self.company_website_entry.grid(row=row, column=1, sticky="ew", padx=10, pady=5)
        row += 1
        
        # Footer Text
        ctk.CTkLabel(self.scroll_frame, text="Report Footer:").grid(row=row, column=0, sticky="nw", padx=10, pady=5)
        self.report_footer_entry = ctk.CTkTextbox(self.scroll_frame, height=60)
        self.report_footer_entry.grid(row=row, column=1, sticky="ew", padx=10, pady=5)
        row += 1
        
        # --- Save Button ---
        row += 1
        self.save_btn = ctk.CTkButton(self.scroll_frame, text="Save Settings", command=self.save_settings, height=40, font=ctk.CTkFont(size=14, weight="bold"))
        self.save_btn.grid(row=row, column=0, columnspan=2, pady=30, padx=20)

    def load_current_settings(self):
        # App Settings
        self.theme_var.set(settings.APP_THEME)
        self.color_theme_var.set(settings.APP_COLOR_THEME)
        
        # Branding Settings
        self.company_name_entry.insert(0, settings.COMPANY_NAME)
        
        self.company_address_entry.delete("1.0", "end")
        self.company_address_entry.insert("1.0", settings.COMPANY_ADDRESS)
        
        self.company_phone_entry.insert(0, settings.COMPANY_PHONE)
        self.company_email_entry.insert(0, settings.COMPANY_EMAIL)
        self.company_website_entry.insert(0, settings.COMPANY_WEBSITE)
        
        self.report_footer_entry.delete("1.0", "end")
        self.report_footer_entry.insert("1.0", settings.REPORT_FOOTER_TEXT)

    def save_settings(self):
        new_config = {
            "APP_NAME": settings.APP_NAME, # Keep existing
            "APP_THEME": self.theme_var.get(),
            "APP_COLOR_THEME": self.color_theme_var.get(),
            "COMPANY_NAME": self.company_name_entry.get(),
            "COMPANY_ADDRESS": self.company_address_entry.get("1.0", "end-1c"),
            "COMPANY_PHONE": self.company_phone_entry.get(),
            "COMPANY_EMAIL": self.company_email_entry.get(),
            "COMPANY_WEBSITE": self.company_website_entry.get(),
            "REPORT_FOOTER_TEXT": self.report_footer_entry.get("1.0", "end-1c")
        }
        
        if settings.save_config(new_config):
            # Update current runtime settings
            settings.APP_THEME = new_config["APP_THEME"]
            settings.APP_COLOR_THEME = new_config["APP_COLOR_THEME"]
            settings.COMPANY_NAME = new_config["COMPANY_NAME"]
            settings.COMPANY_ADDRESS = new_config["COMPANY_ADDRESS"]
            settings.COMPANY_PHONE = new_config["COMPANY_PHONE"]
            settings.COMPANY_EMAIL = new_config["COMPANY_EMAIL"]
            settings.COMPANY_WEBSITE = new_config["COMPANY_WEBSITE"]
            settings.REPORT_FOOTER_TEXT = new_config["REPORT_FOOTER_TEXT"]
            
            # Apply immediate changes where possible
            ctk.set_appearance_mode(settings.APP_THEME)
            ctk.set_default_color_theme(settings.APP_COLOR_THEME)
            
            messagebox.showinfo("Success", "Settings saved successfully! Some changes may require an application restart.")
        else:
            messagebox.showerror("Error", "Failed to save settings.")

    def refresh(self):
        # Reload if needed, though usually not required as this view controls the settings
        pass
