# AutoStock — Automobile Parts Stock Management System

自動車部品 在庫・入出庫管理システム

A web application for managing automobile parts inventory: products by brand and car model, stock IN/OUT movements with full history, low-stock alerts, a monthly movement chart, and an AI chatbot that answers questions from real stock data.

Built with **Django + PostgreSQL**.

## Live Demo

**https://autostock-5cgk.onrender.com**

Demo account — username: `demo` / password: `demo1234`

> Free hosting: the first visit may take about a minute to wake up.

## Features

- **Dashboard** — total products, total stock, low-stock count, today's movements, monthly IN/OUT chart (Chart.js)
- **Products** — list with search (name / code / brand / car model) and category filter; each product has brand, car model, unit, stock, minimum stock, and price
- **Stock IN / OUT** — stock changes only through movements, so history is always saved; OUT is blocked if stock would go below zero
- **Movement History** — every IN/OUT with date, quantity, note, and user
- **Low Stock Alerts** — out-of-stock and low-stock products, plus a notification bell with badge and dropdown on every page
- **AI Chatbot** — floating chat widget on all pages (Google Gemini API); answers questions like "Which products are out of stock?" from live stock data
- **Product Edit / Delete** — edit product details (stock changes only through IN/OUT), delete with confirmation
- **Sales Report** — total sales value, profit (price − cost price), items sold, stock value, best sellers, monthly sales
- **PDF Stock Report** — download the full stock list with total value as a PDF
- **Authentication** — login required on every page; username **or** email login; password reset pages
- **Security** — demo account is read-only (no add/edit/delete, capped movements, chatbot rate limit); login brute-force block (10 wrong tries in 15 minutes); HTTPS + HSTS, secure cookies, 8-hour session; secrets in environment variables, never in code
- **Language** — EN / 日本語 toggle
- **Design** — deep navy + steel-blue theme, warehouse imagery, one shared `base.html` layout (sidebar, search, notifications, profile) for all pages; mobile responsive

## Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python, Django 6 |
| Database | PostgreSQL |
| Frontend | HTML, CSS, JavaScript (separate files), Chart.js |
| AI | Google Gemini API |
| Deployment | Render (web) + Neon (PostgreSQL) |
| Tools | Git, GitHub, PyCharm |

## Project Structure

```
Automobile_Stock/
├── config/            # project settings, root URLs
├── inventory/         # main app
│   ├── models.py      # Category, Product, StockMovement
│   ├── views.py       # dashboard, products, movements, alerts, chatbot
│   ├── urls.py
│   ├── context_processors.py   # low-stock data for every page
│   ├── middleware.py  # login brute-force block
│   ├── backends.py    # email-or-username login
│   ├── templates/inventory/    # base.html + page templates
│   └── static/inventory/       # css / js / img
├── manage.py
└── requirements.txt
```

## How It Works (Django MVT)

- **Model** — database tables (`Category`, `Product`, `StockMovement`) via Django ORM; no raw SQL
- **View** — logic: stock rules, search/filter, chart data, chatbot API call
- **Template** — pages extending one `base.html` (DRY: sidebar/header written once)

Stock is never edited directly. Every change is a `StockMovement` record, so the full history is preserved and mistakes can be traced.

## Setup (Local)

1. Clone the repository:
   ```bash
   git clone https://github.com/lipumehedi/AutoStock.git
   cd AutoStock
   ```
2. Create a virtual environment and install dependencies:
   ```bash
   python -m venv .venv
   .venv\Scripts\activate        # Windows
   pip install -r requirements.txt
   ```
3. Create a PostgreSQL database (e.g. `automobile_stock_db`), then create a `.env` file in the project root:
   ```
   DB_NAME=automobile_stock_db
   DB_USER=postgres
   DB_PASSWORD=your_password
   DB_HOST=localhost
   DB_PORT=5432
   GEMINI_API_KEY=your_gemini_api_key
   ```
   The `.env` file is **never** committed to GitHub.
4. Run migrations and create a user:
   ```bash
   python manage.py migrate
   python manage.py createsuperuser
   ```
5. (Optional) Load sample products:
   ```bash
   python manage.py seed_products
   ```
6. Start the server:
   ```bash
   python manage.py runserver 8001
   ```
   Open http://127.0.0.1:8001/ and log in.

## Future Plans

- Barcode / QR code scanning
- Customer module (CRM)
- Multi-user staff roles
- Expand to Bangladesh — automobile parts stock software, because the auto sector is developing there

## Author

**HASAN MD MEHEDI** — Full Stack Developer (Python / Django).
Portfolio: https://lipumehedi.github.io/mehedi-portfolio

## System Design

Architecture, database design, core logic and security: see [SYSTEM_DESIGN.md](SYSTEM_DESIGN.md).
