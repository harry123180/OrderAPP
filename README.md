# OrderApp - Small Restaurant POS System

A lightweight POS (Point of Sale) system designed for small restaurants with fewer than 5 employees and around 20 tables.

## Features

### Roles & Permissions

| Role | Device | Main Functions |
|------|--------|----------------|
| Owner | Phone/Tablet | System settings, reports, scheduling, payroll |
| Staff | Tablet | POS checkout, clock in/out, view schedule |
| Customer | Phone | Scan QR code to order |

### Key Features

- **Menu Management**: Add, edit, and categorize menu items
- **Table Management**: Set up tables and generate QR codes
- **Employee Management**: Manage staff and hourly wages
- **Customer Ordering**: QR code-based self-ordering
- **POS Checkout**: Quick checkout with change calculation
- **Attendance**: Clock in/out for employees
- **Scheduling**: Shift management (morning/evening)
- **Reports**: Daily and monthly sales reports with charts
- **Payroll**: Automatic salary calculation based on hours worked
- **Multi-language**: Chinese (Traditional) and English support

## Tech Stack

- **Backend**: Python 3.11 + Flask + SQLAlchemy + SQLite
- **Frontend**: Vue 3 + Vite + Pinia + Vue Router + Chart.js
- **QR Code**: qrcode + Pillow

## Quick Start

### Prerequisites

- Python 3.11+
- Node.js 18+
- Conda (recommended)

### Backend Setup

```bash
# Create conda environment (if not exists)
conda create -n OrderApp python=3.11
conda activate OrderApp

# Install dependencies
pip install -r requirements.txt

# Start backend server
python backend/app.py
```

The backend will run at `http://localhost:5000`

### Frontend Setup

```bash
# Navigate to frontend directory
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

The frontend will run at `http://localhost:5173`

## Usage Flow

### 1. Initial Setup (Owner)
1. Login as Owner
2. Add employees (Admin > Employees)
3. Set up tables (Admin > Tables)
4. Add menu items (Admin > Menu)
5. Generate QR codes (Admin > QR Code)

### 2. Customer Ordering
1. Customer scans table QR code
2. Browse menu and add items to cart
3. Submit order
4. Wait for food preparation

### 3. Staff Operations
1. Login as Staff
2. Clock in for the shift
3. View table status on POS dashboard
4. Process checkout when customers are done
5. Clock out at end of shift

### 4. Management (Owner)
- View daily/monthly reports
- Manage employee schedules
- Review and export payroll

## Project Structure

```
OrderApp/
├── backend/
│   ├── app.py              # Flask application entry
│   ├── config.py           # Configuration
│   ├── models/             # SQLAlchemy models
│   ├── routes/             # API endpoints
│   ├── services/           # Business logic
│   └── utils/              # Helper functions
├── frontend/
│   ├── src/
│   │   ├── views/          # Page components
│   │   ├── components/     # Shared components
│   │   ├── stores/         # Pinia stores
│   │   ├── api/            # API client
│   │   ├── router/         # Vue Router
│   │   └── locales/        # i18n translations
│   └── ...
├── database/               # SQLite database
├── qrcodes/               # Generated QR code images
└── requirements.txt
```

## API Endpoints

### Auth `/api/auth`
- `POST /login` - Employee login
- `POST /logout` - Logout
- `GET /me` - Get current user
- `GET /employees` - Get employees for login

### Admin `/api/admin`
- `GET/POST /employees` - Employee management
- `GET/POST /tables` - Table management
- `GET/POST /menu` - Menu management
- `GET /qrcode/:tableId` - Generate QR code
- `GET /reports/daily` - Daily report
- `GET /reports/monthly` - Monthly report
- `GET/POST /schedules` - Schedule management
- `GET /salary/:year/:month` - Salary report

### POS `/api/pos`
- `GET /tables/status` - Get table status
- `GET /orders/:tableId` - Get table orders
- `POST /checkout` - Process checkout

### Customer `/api/customer`
- `GET /menu` - Get menu
- `POST /orders` - Submit order
- `GET /orders/:orderId` - Get order details

### Employee `/api/employee`
- `POST /clock-in` - Clock in
- `POST /clock-out` - Clock out
- `GET /my-hours` - Get working hours
- `GET /my-schedule` - Get schedule

## Network Access

The system automatically detects your local network IP address. When running on a local network:

1. Backend API is accessible at `http://<local-ip>:5000`
2. Frontend is accessible at `http://<local-ip>:5173`
3. QR codes automatically use the local network IP for customer access

## License

MIT License
