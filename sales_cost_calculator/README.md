# Sales Commercial Cost Calculator

An enterprise-grade desktop application for automating commercial pricing calculations, managing products, customers, tax rules, and transactions.

## Features
- **Dashboard**: Overview of sales performance.
- **Product Management**: CRUD operations for products with base cost and category.
- **Customer Management**: Manage customers with region-specific settings.
- **Tax Rules**: Configure sequential tax rules (Percentage/Fixed) on Base, Selling, or Cumulative price.
- **Transaction Engine**: Real-time calculation of margins and taxes with detailed breakdown.
- **Margin Hierarchy**: Resolves margins based on Product > Customer > Global > Default priority.

## Requirements
- Python 3.11+
- Dependencies listed in `requirements.txt`

## Installation

1. Create a virtual environment (optional but recommended):
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Running the Application

To start the application, run:

```bash
python main.py
```

The application will automatically initialize the SQLite database (`data/sales_cost_calculator.db`) and populate it with default data (Global Margin: 15%, Sample Tax Rules) on the first run.

## Packaging (Build Exe)

To package the application into a standalone executable using PyInstaller:

1. Ensure `pyinstaller` is installed:
   ```bash
   pip install pyinstaller
   ```

2. Run the build command:
   ```bash
   pyinstaller --noconfirm --onedir --windowed --name "SalesCalculator" --add-data "config:config" --add-data "database:database" --add-data "repositories:repositories" --add-data "services:services" --add-data "ui:ui" --add-data "utils:utils" main.py
   ```

   *Note: On Windows, use `;` instead of `:` for separating source and destination in `--add-data`.*

3. The executable will be available in the `dist/SalesCalculator` directory.

## Project Structure
- `config/`: Configuration settings.
- `database/`: Database models and engine.
- `repositories/`: Data access layer.
- `services/`: Business logic (Pricing, Tax, Validation).
- `ui/`: CustomTkinter GUI views.
- `utils/`: Utility functions (Logger).
- `data/`: SQLite database storage (created at runtime).
- `logs/`: Application logs (created at runtime).
