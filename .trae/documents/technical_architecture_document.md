## 1. Architecture Design

```mermaid
graph TD
    A[CustomTkinter GUI Layer] --> B[Application Services]
    B --> C[Repository Layer]
    C --> D[SQLAlchemy ORM]
    D --> E[(SQLite Database)]
    
    subgraph "Presentation Layer"
        A1[Dashboard View]
        A2[Product Management]
        A3[Customer Management]
        A4[Tax Rules View]
        A5[Transaction Screen]
    end
    
    subgraph "Application Services"
        B1[Margin Resolver]
        B2[Pricing Engine]
        B3[Tax Engine]
        B4[Validation Service]
    end
    
    subgraph "Repository Layer"
        C1[Product Repository]
        C2[Customer Repository]
        C3[Tax Repository]
        C4[Margin Repository]
        C5[Transaction Repository]
    end
    
    subgraph "Data Layer"
        D
        E
    end
    
    A --> A1
    A --> A2
    A --> A3
    A --> A4
    A --> A5
    
    A1 --> B
    A2 --> B
    A3 --> B
    A4 --> B
    A5 --> B
    
    B --> C1
    B --> C2
    B --> C3
    B --> C4
    B --> C5
    
    C1 --> D
    C2 --> D
    C3 --> D
    C4 --> D
    C5 --> D
    
    D --> E
```

## 2. Technology Description
- **Frontend**: CustomTkinter (modern tkinter alternative) for cross-platform desktop GUI
- **Backend**: Python 3.11+ with SQLAlchemy ORM for database operations
- **Database**: SQLite for local data storage with file-based persistence
- **Architecture**: MVC + Repository Pattern with dependency injection
- **Packaging**: PyInstaller for standalone executable generation
- **Key Dependencies**: 
  - customtkinter>=5.2.0
  - sqlalchemy>=2.0.0
  - alembic>=1.12.0 (for migrations)
  - pyinstaller>=6.0.0
  - python-dateutil>=2.8.0

## 3. Route Definitions
| Route | Purpose |
|-------|---------|
| /dashboard | Main dashboard with metrics and navigation |
| /products | Product management CRUD interface |
| /customers | Customer management CRUD interface |
| /tax-rules | Tax configuration and management |
| /transactions | Transaction creation and management |
| /reports | Transaction history and analytics |

## 4. API Definitions

### 4.1 Core API Endpoints

**Product Management**
```
GET /api/products
POST /api/products
PUT /api/products/{id}
DELETE /api/products/{id}
```

Request (POST/PUT):
| Param Name | Param Type | isRequired | Description |
|------------|------------|------------|-------------|
| code | string | true | Unique product code |
| name | string | true | Product name |
| base_cost | decimal | true | Base cost per unit |
| category | string | false | Product category |
| status | string | true | Active/Inactive status |

**Customer Management**
```
GET /api/customers
POST /api/customers
PUT /api/customers/{id}
DELETE /api/customers/{id}
```

Request (POST/PUT):
| Param Name | Param Type | isRequired | Description |
|------------|------------|------------|-------------|
| name | string | true | Customer name |
| region | string | false | Customer region |
| default_margin | decimal | false | Default margin percentage |
| status | string | true | Active/Inactive status |

**Transaction Creation**
```
POST /api/transactions
```

Request:
| Param Name | Param Type | isRequired | Description |
|------------|------------|------------|-------------|
| customer_id | integer | true | Customer ID |
| items | array | true | Array of transaction items |
| items.product_id | integer | true | Product ID |
| items.quantity | integer | true | Quantity |

Response:
| Param Name | Param Type | Description |
|------------|------------|-------------|
| transaction_id | integer | Created transaction ID |
| total_base | decimal | Total base cost |
| total_margin | decimal | Total margin amount |
| total_tax | decimal | Total tax amount |
| grand_total | decimal | Final total amount |

## 5. Server Architecture Diagram

```mermaid
graph TD
    A[CustomTkinter UI Layer] --> B[Controller Layer]
    B --> C[Service Layer]
    C --> D[Repository Layer]
    D --> E[SQLAlchemy ORM]
    E --> F[(SQLite Database)]
    
    subgraph "Application Layer"
        B1[Product Controller]
        B2[Customer Controller]
        B3[Transaction Controller]
        B4[Tax Controller]
    end
    
    subgraph "Service Layer"
        C1[Margin Resolver Service]
        C2[Pricing Engine Service]
        C3[Tax Engine Service]
        C4[Validation Service]
    end
    
    subgraph "Repository Layer"
        D1[Product Repository]
        D2[Customer Repository]
        D3[Tax Repository]
        D4[Transaction Repository]
    end
    
    B --> B1
    B --> B2
    B --> B3
    B --> B4
    
    B1 --> C
    B2 --> C
    B3 --> C
    B4 --> C
    
    C --> C1
    C --> C2
    C --> C3
    C --> C4
    
    C1 --> D
    C2 --> D
    C3 --> D
    C4 --> D
    
    D --> D1
    D --> D2
    D --> D3
    D --> D4
    
    D1 --> E
    D2 --> E
    D3 --> E
    D4 --> E
    
    E --> F
```

## 6. Data Model

### 6.1 Data Model Definition

```mermaid
erDiagram
    CUSTOMER ||--o{ TRANSACTION : creates
    TRANSACTION ||--|{ TRANSACTION_ITEM : contains
    PRODUCT ||--o{ TRANSACTION_ITEM : included_in
    CUSTOMER ||--o{ MARGIN : has_default
    PRODUCT ||--o{ MARGIN : has_specific
    TAX_RULE }o--o{ TRANSACTION_ITEM : applied_to
    
    CUSTOMER {
        int id PK
        string name
        string region
        decimal default_margin
        string status
        datetime created_at
        datetime updated_at
    }
    
    PRODUCT {
        int id PK
        string code UK
        string name
        decimal base_cost
        string category
        string status
        datetime created_at
        datetime updated_at
    }
    
    TRANSACTION {
        int id PK
        int customer_id FK
        decimal total_base
        decimal total_margin
        decimal total_tax
        decimal grand_total
        datetime created_at
        datetime updated_at
    }
    
    TRANSACTION_ITEM {
        int id PK
        int transaction_id FK
        int product_id FK
        int quantity
        decimal base_total
        decimal margin_percent
        decimal margin_amount
        decimal tax_amount
        decimal final_total
    }
    
    TAX_RULE {
        int id PK
        string tax_name
        string tax_type
        decimal tax_value
        string apply_on
        int sequence_order
        boolean active
        datetime created_at
    }
    
    MARGIN {
        int id PK
        string entity_type
        int entity_id
        decimal margin_percent
        datetime created_at
        datetime updated_at
    }
```

### 6.2 Data Definition Language

**Products Table**
```sql
-- Create products table
CREATE TABLE products (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    code VARCHAR(50) UNIQUE NOT NULL,
    name VARCHAR(200) NOT NULL,
    base_cost DECIMAL(10,2) NOT NULL CHECK (base_cost >= 0),
    category VARCHAR(100),
    status VARCHAR(20) DEFAULT 'active' CHECK (status IN ('active', 'inactive')),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create indexes
CREATE INDEX idx_products_code ON products(code);
CREATE INDEX idx_products_category ON products(category);
CREATE INDEX idx_products_status ON products(status);
```

**Customers Table**
```sql
-- Create customers table
CREATE TABLE customers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(200) NOT NULL,
    region VARCHAR(100),
    default_margin DECIMAL(5,2) DEFAULT 0.00 CHECK (default_margin >= 0 AND default_margin <= 100),
    status VARCHAR(20) DEFAULT 'active' CHECK (status IN ('active', 'inactive')),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create indexes
CREATE INDEX idx_customers_name ON customers(name);
CREATE INDEX idx_customers_region ON customers(region);
CREATE INDEX idx_customers_status ON customers(status);
```

**Tax Rules Table**
```sql
-- Create tax_rules table
CREATE TABLE tax_rules (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    tax_name VARCHAR(100) NOT NULL,
    tax_type VARCHAR(20) NOT NULL CHECK (tax_type IN ('percentage', 'fixed')),
    tax_value DECIMAL(10,2) NOT NULL CHECK (tax_value >= 0),
    apply_on VARCHAR(20) NOT NULL CHECK (apply_on IN ('base', 'selling', 'cumulative')),
    sequence_order INTEGER NOT NULL DEFAULT 1,
    active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create indexes
CREATE INDEX idx_tax_rules_active ON tax_rules(active);
CREATE INDEX idx_tax_rules_sequence ON tax_rules(sequence_order);
```

**Margins Table**
```sql
-- Create margins table
CREATE TABLE margins (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    entity_type VARCHAR(20) NOT NULL CHECK (entity_type IN ('global', 'customer', 'product')),
    entity_id INTEGER,
    margin_percent DECIMAL(5,2) NOT NULL CHECK (margin_percent >= 0 AND margin_percent <= 100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(entity_type, entity_id)
);

-- Create indexes
CREATE INDEX idx_margins_entity ON margins(entity_type, entity_id);
```

**Transactions Table**
```sql
-- Create transactions table
CREATE TABLE transactions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id INTEGER NOT NULL,
    total_base DECIMAL(10,2) NOT NULL DEFAULT 0.00,
    total_margin DECIMAL(10,2) NOT NULL DEFAULT 0.00,
    total_tax DECIMAL(10,2) NOT NULL DEFAULT 0.00,
    grand_total DECIMAL(10,2) NOT NULL DEFAULT 0.00,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (customer_id) REFERENCES customers(id)
);

-- Create indexes
CREATE INDEX idx_transactions_customer ON transactions(customer_id);
CREATE INDEX idx_transactions_created ON transactions(created_at);
```

**Transaction Items Table**
```sql
-- Create transaction_items table
CREATE TABLE transaction_items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    transaction_id INTEGER NOT NULL,
    product_id INTEGER NOT NULL,
    quantity INTEGER NOT NULL CHECK (quantity > 0),
    base_total DECIMAL(10,2) NOT NULL,
    margin_percent DECIMAL(5,2) NOT NULL,
    margin_amount DECIMAL(10,2) NOT NULL,
    tax_amount DECIMAL(10,2) NOT NULL,
    final_total DECIMAL(10,2) NOT NULL,
    FOREIGN KEY (transaction_id) REFERENCES transactions(id) ON DELETE CASCADE,
    FOREIGN KEY (product_id) REFERENCES products(id)
);

-- Create indexes
CREATE INDEX idx_transaction_items_transaction ON transaction_items(transaction_id);
CREATE INDEX idx_transaction_items_product ON transaction_items(product_id);
```

**Initial Data Setup**
```sql
-- Insert default global margin
INSERT INTO margins (entity_type, entity_id, margin_percent) VALUES ('global', NULL, 15.00);

-- Insert sample tax rules
INSERT INTO tax_rules (tax_name, tax_type, tax_value, apply_on, sequence_order, active) VALUES
('VAT', 'percentage', 18.00, 'selling', 1, TRUE),
('Service Tax', 'percentage', 5.00, 'cumulative', 2, TRUE);

-- Enable foreign key constraints
PRAGMA foreign_keys = ON;
```