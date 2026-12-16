# AutoStock — System Design

## 1. Overview
AutoStock is a web-based automobile parts inventory system.
Users log in, manage products, record stock IN/OUT, see low-stock alerts,
sales/profit reports, PDF reports, and ask an AI chatbot about stock.
The site is live at https://autostock-5cgk.onrender.com (demo / demo1234).

## 2. Architecture

```
User (PC / Mobile browser)
        |  HTTPS
        v
Render (Web hosting)
  Django 6 app (Gunicorn + WhiteNoise)
  - Middleware: Security, CSRF, Auth, Login brute-force block
  - Views: Dashboard, Products, Movements, Alerts, Sales, PDF, Chatbot
  - Templates: one shared base.html (DRY), separate CSS/JS files
        |                         |
        v                         v
Neon PostgreSQL              Google Gemini API
(products, movements,        (AI chatbot answers
 users, sessions)             from live stock data)
```

## 3. Main Components
- **Frontend:** HTML, CSS (glassy navy/steel-blue theme), JavaScript
  (chart, notification menu, profile menu, language toggle EN/日本語,
  chatbot widget), Chart.js for monthly IN/OUT chart. Mobile responsive.
- **Backend:** Python + Django 6, class-based views, LoginRequiredMixin
  on every page, email-or-username login.
- **Database:** PostgreSQL on Neon (does not expire).
- **AI:** Google Gemini API (gemini-3.5-flash-lite). The view builds a
  stock summary from the database and sends it with the question.
- **Reports:** ReportLab generates the PDF stock report.
- **Deployment:** Render free web service (Singapore), auto-deploy on
  GitHub push. Secrets in environment variables, never in code.

## 4. Database Design
- **Category** — id, name (Brake, Battery, Tire, Engine, Oil, Filter)
- **Product** — id, name, code (unique), category (FK), brand, car_model,
  unit, stock, min_stock, cost_price, price, created_at, updated_at
- **StockMovement** — id, product (FK), movement_type (IN/OUT),
  quantity, note, user (FK), created_at
- **User** — Django built-in auth user (lipu = admin, demo = read-only)

## 5. Core Business Logic
- Stock changes **only** through StockMovement (history always saved).
- IN adds stock, OUT subtracts stock.
- OUT is blocked if stock would go below zero.
- Edit form cannot change stock directly.
- Low stock = stock <= min_stock → alerts page + notification bell.
- Profit = quantity x (price - cost_price).

## 6. Security Design
- Login required on every page; demo account is read-only
  (no add/edit/delete, IN/OUT capped, chatbot rate-limited).
- Login brute-force block: 10 wrong tries in 15 minutes = blocked.
- HTTPS + HSTS, secure cookies, session timeout 8 hours.
- DEBUG off in production; secrets (SECRET_KEY, DATABASE_URL,
  GEMINI_API_KEY) in environment variables.
- CSRF protection on all forms; passwords hashed by Django.

## 7. Request Flow (example: Stock OUT)
1. User submits OUT form → CSRF + login check in middleware.
2. View validates quantity <= current stock.
3. In one transaction: movement saved + product stock decreased.
4. Dashboard, chart, alerts and sales report update from the same data.

## 8. Future Scaling
- Customer module (CRM), barcode/QR scan, multi-user staff roles.
- Paid always-on hosting, database backups, Redis cache if users grow.
