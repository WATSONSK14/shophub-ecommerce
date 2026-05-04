<p align="center">
  <h1 align="center">🛒 ShopHub</h1>
  <p align="center">
    A full-featured, production-ready e-commerce platform built with Flask
    <br />
    <a href="#features"><strong>Explore Features »</strong></a>
    ·
    <a href="#getting-started"><strong>Getting Started »</strong></a>
    ·
    <a href="#deployment"><strong>Deploy »</strong></a>
  </p>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.11-blue?logo=python&logoColor=white" alt="Python" />
  <img src="https://img.shields.io/badge/Flask-2.3-green?logo=flask&logoColor=white" alt="Flask" />
  <img src="https://img.shields.io/badge/Stripe-Integrated-blueviolet?logo=stripe&logoColor=white" alt="Stripe" />
  <img src="https://img.shields.io/badge/Tests-172_Passed_|_Pytest-brightgreen?logo=pytest&logoColor=white" alt="Tests" />
  <img src="https://img.shields.io/badge/Docker-Ready-2496ED?logo=docker&logoColor=white" alt="Docker" />
  <img src="https://img.shields.io/badge/Render-Deployed-46E3B7?logo=render&logoColor=white" alt="Render" />
  <img src="https://img.shields.io/badge/License-MIT-yellow" alt="License" />
</p>

---

## 📋 Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Getting Started](#getting-started)
- [Environment Variables](#environment-variables)
- [Database](#database)
- [Stripe Integration](#stripe-integration)
- [Testing](#testing)
- [Deployment](#deployment)
- [Screenshots](#screenshots)
- [License](#license)

---

## Overview

**ShopHub** is a modern, full-stack e-commerce web application designed for real-world use. It features a complete shopping experience — from product browsing and cart management to secure Stripe-powered checkout — along with a comprehensive admin dashboard for managing products, categories, orders, and users.

Built with a clean, modular architecture following the **Application Factory** pattern, ShopHub is ready for production deployment on platforms like Render with Docker support.

---

## Features

### 🛍️ Customer-Facing
| Feature | Description |
|---------|-------------|
| **Product Catalog** | Browse products by category with detailed product pages |
| **Shopping Cart** | Add/remove items, update quantities with real-time price updates |
| **Secure Checkout** | Stripe Checkout integration with webhook-based payment verification |
| **User Accounts** | Registration, login, email verification, and password reset |
| **Order History** | View past orders with detailed order information |
| **User Profile** | Manage account settings and view order history |
| **Contact & About** | Static pages for business information |

### 🔧 Admin Panel
| Feature | Description |
|---------|-------------|
| **Dashboard** | Overview of store metrics and analytics |
| **Product Management** | Full CRUD operations with image upload |
| **Category Management** | Organize products into categories with CRUD |
| **Order Management** | View and manage customer orders with status updates |
| **User Management** | View registered users |

### 🔒 Security & Infrastructure
| Feature | Description |
|---------|-------------|
| **Authentication** | Flask-Login with session protection |
| **Email Verification** | Token-based email verification flow |
| **Password Reset** | Secure password reset via email |
| **Rate Limiting** | Flask-Limiter to prevent brute-force attacks |
| **CSRF Protection** | Flask-WTF CSRF tokens on all forms |
| **Logging** | Rotating file-based logging with error tracking |
| **Database Migrations** | Flask-Migrate / Alembic for schema versioning |

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| **Backend** | Python 3.11, Flask 2.3 |
| **Database** | SQLAlchemy 2.0 (SQLite dev / PostgreSQL prod) |
| **ORM** | Flask-SQLAlchemy with DeclarativeBase |
| **Migrations** | Flask-Migrate + Alembic |
| **Authentication** | Flask-Login |
| **Forms** | Flask-WTF + WTForms |
| **Payments** | Stripe Checkout + Webhooks |
| **Email** | Flask-Mail (SMTP) |
| **Rate Limiting** | Flask-Limiter |
| **URL Slugs** | python-slugify |
| **Templating** | Jinja2 |
| **Frontend** | HTML5, CSS3, JavaScript |
| **Deployment** | Docker + Gunicorn on Render |
| **Testing** | Pytest — 172 tests across 25 files (unit, integration, e2e) |

---

## Project Structure

```
ShopHub/
├── app/
│   ├── __init__.py              # Application factory (create_app)
│   ├── extensions.py            # Flask extensions initialization
│   ├── models/                  # Database models
│   │   ├── user.py              # User model
│   │   ├── product.py           # Product model
│   │   ├── category.py          # Category model
│   │   ├── order.py             # Order model
│   │   ├── order_item.py        # Order item model
│   │   └── token.py             # Email verification token model
│   ├── routes/                  # Route blueprints
│   │   ├── admin/               # Admin routes (dashboard, products, categories, orders, users)
│   │   ├── auth/                # Authentication routes (login, register, verification)
│   │   ├── public/              # Public routes (home, products, cart, checkout, profile)
│   │   └── payment/             # Stripe payment & webhook routes
│   ├── forms/                   # WTForms form classes
│   │   ├── admin/               # Admin forms (product, category)
│   │   ├── auth/                # Auth forms (login, register)
│   │   └── public/              # Public forms (cart)
│   ├── services/                # Business logic services
│   │   ├── file_service.py      # File upload handling
│   │   ├── mail_service.py      # Email sending service
│   │   └── token_service.py     # Token generation & validation
│   ├── utils/                   # Utility functions
│   ├── templates/               # Jinja2 HTML templates
│   │   ├── base.html            # Base layout template
│   │   ├── admin/               # Admin panel templates
│   │   ├── auth/                # Authentication templates
│   │   └── public/              # Public-facing templates
│   └── static/                  # Static assets
│       ├── css/                 # Stylesheets (main, shop, admin, email-verification)
│       ├── js/                  # JavaScript files
│       ├── images/              # Static images
│       └── uploads/             # User-uploaded product images
├── migrations/                  # Alembic database migrations
├── tests/                       # Pytest test suite
│   ├── conftest.py              # Test fixtures & configuration
│   ├── models/                  # Model unit tests
│   ├── routes/                  # Route integration tests
│   └── services/                # Service layer tests
├── config.py                    # Configuration classes (Dev/Prod)
├── run.py                       # Application entry point
├── requirements.txt             # Python dependencies
├── Dockerfile                   # Docker container configuration
├── .dockerignore                # Docker build exclusions
├── .env.example                 # Environment variable template
├── .gitignore                   # Git exclusions
└── pytest.ini                   # Pytest configuration
```

---

## Getting Started

### Prerequisites

- **Python 3.11+**
- **pip** (Python package manager)
- **Git**
- **Stripe Account** (for payment processing, [sign up free](https://stripe.com))

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/WATSONSK14/shophub-ecommerce.git
   cd shophub-ecommerce
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv .venv

   # Windows
   .venv\Scripts\activate

   # macOS/Linux
   source .venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   ```bash
   # Copy the example and fill in your values
   cp .env.example .env
   ```

5. **Initialize the database**
   ```bash
   # The database is automatically created on first run
   python run.py
   ```

6. **Access the application**
   ```
   http://localhost:5000
   ```

---

## Environment Variables

Create a `.env` file in the project root (see `.env.example` for the template):

| Variable | Description | Required |
|----------|-------------|----------|
| `FLASK_ENV` | Environment mode (`development` / `production`) | ✅ |
| `SECRET_KEY` | Flask secret key for session security | ✅ |
| `PORT` | Server port number | ❌ (default: 5000) |
| `DATABASE_URL` | Database connection URI | ❌ (default: SQLite) |
| `MAIL_SERVER` | SMTP server address | ✅ |
| `MAIL_PORT` | SMTP port | ✅ |
| `MAIL_USE_TLS` | Enable TLS encryption | ✅ |
| `MAIL_USERNAME` | SMTP username | ✅ |
| `MAIL_PASSWORD` | SMTP app password | ✅ |
| `MAIL_DEFAULT_SENDER` | Default sender email | ✅ |
| `STRIPE_SECRET_KEY` | Stripe API secret key | ✅ |
| `STRIPE_WEBHOOK_SECRET` | Stripe webhook signing secret | ✅ |

> ⚠️ **Security Note:** Never commit your `.env` file. The `.gitignore` is already configured to exclude it.

---

## Database

### Development
ShopHub uses **SQLite** by default for local development. The database file is automatically created at `instance/database.db` on first run.

### Production
For production, configure `DATABASE_URL` in your environment to use **PostgreSQL**:
```
DATABASE_URL=postgresql://user:password@host:port/dbname
```

### Migrations
```bash
# Create a new migration
flask db migrate -m "Description of changes"

# Apply migrations
flask db upgrade

# Rollback last migration
flask db downgrade
```

---

## Stripe Integration

ShopHub uses **Stripe Checkout** for secure payment processing.

### Setup

1. Create a [Stripe account](https://dashboard.stripe.com/register)
2. Get your **Secret Key** from the [Stripe Dashboard](https://dashboard.stripe.com/apikeys)
3. Set up a webhook endpoint pointing to `/payment/webhook`
4. Get the **Webhook Signing Secret**
5. Add both keys to your `.env` file

### Payment Flow

```
Customer clicks "Checkout"
        ↓
Cart validated & order created in DB (status: "pending")
        ↓
Stripe Checkout Session created
        ↓
Customer redirected to Stripe's hosted payment page
        ↓
On success → Webhook received → Order status updated to "paid"
        ↓
Customer redirected to success page
```

### Testing Payments
Use Stripe's test card numbers:
| Card | Number |
|------|--------|
| **Success** | `4242 4242 4242 4242` |
| **Decline** | `4000 0000 0000 0002` |
| **Auth Required** | `4000 0025 0000 3155` |

---

## Testing

ShopHub features a **comprehensive test suite** with **172 tests** across **25 test files**, covering every layer of the application — from database models to Stripe webhook handlers. **All 172 tests pass.**

### Test Architecture

```
tests/
├── conftest.py                           # Fixtures: in-memory SQLite, test client, FK enforcement
├── models/                               # ── Unit Tests (6 files) ──
│   ├── test_user_model.py                # User creation, password hashing, role checks
│   ├── test_product_model.py             # Product CRUD, category relationships, slug generation
│   ├── test_category_model.py            # Category CRUD, product associations
│   ├── test_order_model.py               # Order lifecycle, status transitions
│   ├── test_order_item_model.py          # Line items, quantity & price calculations
│   └── test_token_model.py               # Token generation, expiry, validation
├── routes/                               # ── Integration Tests (17 files) ──
│   ├── admin/                            # Admin panel (5 files)
│   │   ├── test_admin_dashboard.py       # Dashboard access, metrics display
│   │   ├── test_admin_category.py        # Category CRUD endpoints
│   │   ├── test_admin_product.py         # Product CRUD with image uploads
│   │   ├── test_admin_order.py           # Order management endpoints
│   │   └── test_admin_required_utils.py  # Admin role guard decorator
│   ├── auth/                             # Authentication (5 files)
│   │   ├── test_auth_login.py            # Login flow, session handling
│   │   ├── test_auth_register.py         # Registration, validation rules
│   │   ├── test_auth_email.py            # Email verification flow
│   │   ├── test_auth_password.py         # Password reset flow
│   │   └── test_auth_username.py         # Username change flow
│   ├── public/                           # Storefront (5 files)
│   │   ├── test_public_cart.py           # Cart add/remove/update operations
│   │   ├── test_public_checkout.py       # Checkout flow & order creation
│   │   ├── test_public_products.py       # Product listing & detail pages
│   │   ├── test_public_categories.py     # Category browsing
│   │   └── test_public_profile.py        # User profile & order history
│   └── payment/                          # Payment (2 files)
│       ├── test_payment_payment.py       # Stripe checkout session creation
│       └── test_payment_webhook.py       # Webhook signature verification & order updates
└── services/                             # ── Service Tests (2 files) ──
    ├── test_file_service.py              # File upload handling
    └── test_mail_service.py              # Email sending service
```

### Key Testing Practices

- **Isolated Environment** — Each test runs against an in-memory SQLite database, fully reset between tests
- **Foreign Key Enforcement** — SQLite FK pragma enabled via SQLAlchemy event listener for data integrity
- **No External Dependencies** — CSRF disabled, secrets hardcoded for deterministic test runs
- **Layered Coverage** — Models → Services → Routes → Payments, ensuring bugs are caught at the right level

### Running Tests

```bash
# Run all tests
pytest

# Run with verbose output
pytest -v

# Run a specific test layer
pytest tests/models/           # Unit tests only
pytest tests/routes/admin/     # Admin integration tests
pytest tests/routes/payment/   # Payment & webhook tests

# Run with coverage report
pytest --cov=app --cov-report=html
```

---

## Deployment

### Docker

```bash
# Build the Docker image
docker build -t shophub .

# Run the container
docker run -p 5000:5000 --env-file .env shophub
```

### Render (Production)

ShopHub is configured for deployment on [Render](https://render.com):

1. Connect your GitHub repository to Render
2. Create a new **Web Service**
3. Set the environment to **Docker**
4. Configure all environment variables in the Render dashboard
5. Set `DATABASE_URL` to your Render PostgreSQL instance
6. Add Stripe webhook endpoint: `https://your-app.onrender.com/payment/webhook`

The `Dockerfile` is pre-configured with:
- Python 3.11 slim base image
- Gunicorn with 4 workers
- Automatic log directory creation
- Production-ready settings

---

## Screenshots

### 🏠 Storefront

| Home Page | Product Detail |
|:---------:|:--------------:|
| ![Home Page](screenshots/home.png) | ![Product Detail](screenshots/product_detail.png) |

| Category Page | About Page |
|:-------------:|:----------:|
| ![Category](screenshots/category.png) | ![About](screenshots/about.png) |

### 🔐 Authentication

| Login | Register |
|:-----:|:--------:|
| ![Login](screenshots/login.png) | ![Register](screenshots/register.png) |

### 🛒 Shopping & Checkout

| Shopping Cart | Checkout | Order Success |
|:-------------:|:--------:|:-------------:|
| ![Cart](screenshots/cart.png) | ![Checkout](screenshots/checkout.png) | ![Order Success](screenshots/order_success.png) |

### 👤 User Profile

| Profile | Order History | Order Detail |
|:-------:|:-------------:|:------------:|
| ![Profile](screenshots/profile.png) | ![Orders](screenshots/user_orders.png) | ![Order Detail](screenshots/user_order_detail.png) |

### ⚙️ Admin Panel

| Dashboard | Product Management |
|:---------:|:------------------:|
| ![Dashboard](screenshots/admin_dashboard.png) | ![Products](screenshots/admin_products.png) |

| Category Management | Order Management |
|:-------------------:|:----------------:|
| ![Categories](screenshots/admin_categories.png) | ![Orders](screenshots/admin_orders.png) |

| User Management |
|:---------------:|
| ![Users](screenshots/admin_users.png) |

---

## License

This project is licensed under the **MIT License** — see the [LICENSE](LICENSE) file for details.

---

## Author

Built with ❤️ by [WATSONSK14](https://github.com/WATSONSK14)
