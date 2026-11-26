# 🛒 IntelliGrocery

<div align="center">

### A smarter way to shop, manage, and understand grocery sales

An intelligent grocery storefront and admin dashboard, backed by a REST API and a
Python service for forecasting, customer segmentation, and market basket analysis.

<br />

![React](https://img.shields.io/badge/React-18-149ECA?style=for-the-badge&logo=react&logoColor=white)
![TypeScript](https://img.shields.io/badge/TypeScript-5-3178C6?style=for-the-badge&logo=typescript&logoColor=white)
![Node.js](https://img.shields.io/badge/Node.js-20-43853D?style=for-the-badge&logo=nodedotjs&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-Python-009688?style=for-the-badge&logo=fastapi&logoColor=white)
![SQLite](https://img.shields.io/badge/Database-SQLite-07405E?style=for-the-badge&logo=sqlite&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-ready-2496ED?style=for-the-badge&logo=docker&logoColor=white)

</div>

---

## ✨ What you can do

| 🛍️ Shop | 🧑‍💼 Manage | 📊 Discover |
|:--|:--|:--|
| Browse and search grocery products, manage a cart, and review orders. | Manage products and view sales, inventory, and customer analytics. | Explore demand forecasts, customer segments, and product associations. |

### Storefront

- Customer registration and sign-in with token-based authentication
- Product catalog, cart, checkout, and order history
- Product search and product image uploads

### Admin workspace

- Product management and inventory visibility
- Sales KPIs, sales trends, top products, and category summaries
- Low-stock alerts and recent orders
- CSV and PDF report endpoints
- Live communication with Socket.IO

### Machine-learning tools

- **Demand forecasting** from historical sales using linear regression
- **Customer segmentation** using K-Means clustering
- **Market basket analysis** with Apriori frequent itemsets and association rules

> **Scope note:** The current ML service exposes forecasting, clustering, and market
> basket analysis. Other advanced techniques mentioned in older project descriptions
> are not part of the current implementation.

---

## 🧭 How it fits together

```mermaid
flowchart LR
    Shopper["🛍️ Customer / Admin"]
    Web["⚛️ React + Vite<br/>Web application"]
    API["🟩 Express + TypeScript<br/>REST API + Socket.IO"]
    Store[("🗄️ SQLite<br/>Application data")]
    ML["🐍 FastAPI<br/>ML service"]

    Shopper --> Web
    Web <-->|REST / realtime| API
    API <--> Store
    API -->|Forecast · Cluster · MBA| ML
```

### Technology at a glance

| Layer | Technologies |
|:--|:--|
| Web client | React 18, TypeScript, Vite, Tailwind CSS, Recharts |
| Application API | Node.js 20, Express, TypeScript, Socket.IO |
| Data store | SQLite via `better-sqlite3` |
| ML API | Python 3.11, FastAPI, scikit-learn, pandas, mlxtend |
| Deployment | Docker Compose, Nginx |

---

## 🚀 Run locally

### Requirements

- Node.js 20 or newer and npm
- Python 3.11 and pip

Open a terminal at the repository root. Start each component in its own terminal.

### 1. Configure the API secret

Set a unique `JWT_SECRET` in a root-level `.env` file before starting the backend:

```env
JWT_SECRET=replace-with-a-long-random-secret
```

Do not commit real secrets. The backend currently has a development fallback, so
configure this value explicitly—especially outside a local development environment.

### 2. Start the backend

```bash
cd backend
npm ci
npm run init-db
npm run dev
```

The API listens on **http://localhost:5000**. Its health endpoint is
**http://localhost:5000/health**.

### 3. Start the ML service

```bash
cd ml
python -m venv .venv
```

Activate the virtual environment, then install and run the service:

```bash
# macOS / Linux
source .venv/bin/activate

# Windows PowerShell (use this instead of the command above)
# .\.venv\Scripts\Activate.ps1

pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

The ML service is available at **http://localhost:8000**; interactive API
documentation is at **http://localhost:8000/docs**.

### 4. Start the web app

```bash
cd frontend
npm ci
npm run dev
```

Open **http://localhost:5173**. The Vite development server proxies API, uploads,
and Socket.IO requests to the backend.

---

## 🐳 Run with Docker Compose

From the repository root:

```bash
docker compose up --build
```

| Service | Local address |
|:--|:--|
| Web app | [http://localhost](http://localhost) |
| Backend API | [http://localhost:5000/health](http://localhost:5000/health) |
| ML API | [http://localhost:8000/docs](http://localhost:8000/docs) |

Stop the services with `Ctrl+C`, or run `docker compose down`.

> **Database note:** The backend currently reads and writes SQLite
> (`intelligrocery.db`). The Compose file also starts a PostgreSQL container, but
> the application backend is not configured to use it. Do not assume PostgreSQL is
> the active application database.

---

## 🔌 API map

### Express application API

| Area | Base path | Capabilities |
|:--|:--|:--|
| Authentication | `/api/auth` | Register and sign in |
| Products | `/api/products` | Browse and manage products |
| Cart | `/api/cart` | Read and update the shopping cart |
| Orders | `/api/orders` | Place and review orders |
| Analytics | `/api/analytics` | Admin dashboard metrics |
| Reports | `/api/reports` | CSV and PDF reports |
| Health | `/health` | Service status |

### FastAPI machine-learning service

| Endpoint | Method | Purpose |
|:--|:--:|:--|
| `/forecast` | `POST` | Forecast future sales from historical values |
| `/cluster` | `POST` | Group customers using order and spend data |
| `/mba` | `POST` | Find frequent itemsets and association rules from transactions |
| `/health` | `GET` | Service status |

Use the interactive docs at **http://localhost:8000/docs** to inspect request and
response schemas.

---

## 🗂️ Project layout

```text
.
├── backend/
│   ├── src/
│   │   ├── routes/          # Auth, products, cart, orders, analytics, reports
│   │   ├── middleware/      # Authentication and role checks
│   │   ├── db.ts            # SQLite connection
│   │   └── schema.sql       # Database schema
│   └── package.json
├── frontend/
│   └── src/
│       ├── components/      # Shared UI
│       ├── context/         # Authentication state
│       └── pages/           # Customer and admin screens
├── ml/
│   ├── endpoints/           # Forecast, cluster, and MBA routes
│   └── main.py              # FastAPI application
├── docs/                    # Architecture and database diagrams
└── docker-compose.yml
```

## 📚 Project docs

- [System architecture](docs/System_Architecture.md)
- [Database ER diagram](docs/Database_ER_Diagram.md)

---

<div align="center">

**IntelliGrocery** · Smart shopping meets actionable grocery analytics

</div>
