## 1. Product Overview
Sales Commercial Cost Calculator is an enterprise-grade desktop application designed to automate complex commercial pricing calculations for sales teams. It handles multi-level margin resolution, sequential tax application, and transaction management with real-time calculations.

The application solves manual pricing errors, reduces calculation time from hours to seconds, and provides audit trails for commercial transactions. Target users include sales managers, pricing analysts, and finance teams in manufacturing and distribution companies.

## 2. Core Features

### 2.1 User Roles
| Role | Registration Method | Core Permissions |
|------|-------------------|------------------|
| Sales User | Local application access | Create/view transactions, manage products/customers |
| Pricing Manager | Local application access | Full CRUD on all modules, tax rule management |
| Admin | Local application access | System configuration, user management, audit logs |

### 2.2 Feature Module
The application consists of the following main modules:
1. **Dashboard**: Overview with key metrics, recent transactions, and quick actions.
2. **Product Management**: CRUD operations for products with base costs and categories.
3. **Customer Management**: Customer profiles with region-specific margin defaults.
4. **Tax Rules**: Multi-tax configuration with sequential application rules.
5. **Transaction Screen**: Multi-product transaction creation with real-time calculation breakdown.
6. **Reports**: Transaction history and pricing analysis tools.

### 2.3 Page Details
| Page Name | Module Name | Feature description |
|-----------|-------------|---------------------|
| Dashboard | Metrics Panel | Display total transactions, revenue, top products, and margin analysis with charts. |
| Dashboard | Quick Actions | Provide shortcuts to create transaction, add product, or view recent activity. |
| Product Management | Product List | Show searchable product grid with code, name, base cost, category, and status. |
| Product Management | Product Form | Create/edit product with validation, unique code generation, and status toggle. |
| Product Management | Bulk Operations | Import/export products via CSV with validation and error reporting. |
| Customer Management | Customer List | Display customer grid with name, region, default margin, and transaction count. |
| Customer Management | Customer Form | Create/edit customer profiles with region selection and margin configuration. |
| Tax Rules | Tax Configuration | Manage multiple tax types (percentage/fixed) with sequence order and application rules. |
| Tax Rules | Tax Preview | Test tax calculations with sample data before activation. |
| Transaction Screen | Product Selection | Search and add multiple products with quantity input and real-time pricing. |
| Transaction Screen | Calculation Breakdown | Display line-by-line base cost, margin, tax calculations, and final totals. |
| Transaction Screen | Save/Print | Save transaction to database and generate printable quotation with company branding. |

## 3. Core Process
**Standard User Flow:**
1. User launches application and views Dashboard for overview
2. Navigates to Product/Customer management to setup master data
3. Configures Tax Rules with appropriate sequences and application logic
4. Creates new Transaction by selecting customer and adding products
5. System automatically calculates margins based on hierarchy (Product > Customer > Global > Default)
6. Applies taxes sequentially based on configured rules
7. Reviews calculation breakdown and saves transaction
8. Generates quotation document for customer

**Admin Flow:**
1. Accesses system configuration for global settings
2. Manages user permissions and audit logs
3. Performs database maintenance and backup operations

```mermaid
graph TD
    A[Dashboard] --> B[Product Management]
    A --> C[Customer Management]
    A --> D[Tax Rules]
    A --> E[Transaction Screen]
    B --> E
    C --> E
    D --> E
    E --> F[Transaction Reports]
    E --> G[Quotation Document]
```

## 4. User Interface Design

### 4.1 Design Style
- **Primary Colors**: Deep blue (#1E3A8A) for headers, white background with light gray (#F3F4F6) accents
- **Secondary Colors**: Green (#10B981) for success states, red (#EF4444) for errors, amber (#F59E0B) for warnings
- **Button Style**: Rounded corners (8px radius), subtle shadows, hover animations
- **Typography**: Segoe UI for Windows, system fonts for cross-platform consistency
- **Layout**: Card-based design with consistent spacing (8px grid system)
- **Icons**: Material Design icons for consistency and clarity

### 4.2 Page Design Overview
| Page Name | Module Name | UI Elements |
|-----------|-------------|-------------|
| Dashboard | Metrics Cards | Large numeric displays with trend indicators, using card layout with shadow effects. |
| Dashboard | Charts | Interactive bar/line charts using embedded plotting library with hover tooltips. |
| Product Management | Data Grid | Sortable columns, row selection, inline editing, pagination with 25/50/100 row options. |
| Product Management | Search Bar | Real-time filtering with debounce, clear button, and advanced filter options. |
| Transaction Screen | Product Selector | Autocomplete dropdown with product images, pricing preview, and quantity spinners. |
| Transaction Screen | Calculation Panel | Collapsible sections showing base costs, margins, taxes with color-coded breakdown. |

### 4.3 Responsiveness
Desktop-first design optimized for 1366x768 minimum resolution with support for high-DPI displays. Application scales appropriately for laptop and desktop monitors with responsive grid layouts that adapt to window resizing.

### 4.4 3D Scene Guidance
Not applicable - this is a 2D business application with data-driven interface.