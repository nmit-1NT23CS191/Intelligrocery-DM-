# 🛒 IntelliGrocery MBA

<div align="center">

### Shop smarter. See the patterns behind every basket.

A Streamlit grocery storefront and analytics workspace combining personalized
shopping, inventory tools, and market basket analysis.

<br />

![Python](https://img.shields.io/badge/Python-3.8%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-app-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-database-4169E1?style=for-the-badge&logo=postgresql&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-analytics-150458?style=for-the-badge&logo=pandas&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-PostgreSQL-2496ED?style=for-the-badge&logo=docker&logoColor=white)

</div>

---

## ✨ Explore the app

| 🛍️ Shop | 🧑‍💼 Manage | 📊 Analyze |
|:--|:--|:--|
| Browse products, manage a cart and wishlist, review orders, and get basket-based recommendations. | Review sales and inventory, manage products and users, and explore business settings. | Explore transaction patterns, association rules, customer activity, and sales trends. |

### Shopper experience

- Product catalog with search, filters, and cart controls
- Purchase history, wishlist, and profile/settings pages
- Recommendations informed by Apriori association rules
- Optional shopping assistant for catalog questions and conversational help

### Admin workspace

- KPI dashboard, sales and customer analytics, and product summaries
- Inventory and product management
- User administration and account activity
- Configurable Apriori analysis and real-time transaction simulation

### Market basket analysis

- Transaction encoding and frequent-itemset mining
- Association-rule analysis with support, confidence, and lift
- Recommendation scoring and multi-cart comparison
- Incremental-learning simulation and support/confidence sensitivity analysis
- Charts and visual summaries built with Plotly

---

## 🧭 Architecture

```mermaid
flowchart LR
    Visitor["🛒 Shopper / Admin"]
    App["🎈 Streamlit application<br/>Storefront · Admin · MBA"]
    Logic["🧠 Python data and Apriori layers"]
    Database[("🐘 PostgreSQL<br/>Products · Orders · Transactions")]
    History[("💬 Local SQLite<br/>Assistant chat history")]
    Assistant["🤖 Optional AI provider"]

    Visitor --> App
    App --> Logic
    Logic <--> Database
    App --> History
    App -. optional configured replies .-> Assistant
```

### Stack

| Layer | Technologies |
|:--|:--|
| Application | Python, Streamlit |
| Data and visualization | Pandas, NumPy, Plotly, scikit-learn |
| Basket analysis | Python Apriori engine and association-rule metrics |
| Database | PostgreSQL, psycopg2 |
| Optional assistant | OpenAI-compatible local gateway or configured AI provider |

---

## 🚀 Quick start

### Prerequisites

- Python 3.8 or newer
- Docker Desktop (or a local PostgreSQL 15+ server)

### 1. Configure local settings

Copy the safe template and edit `.env` with your own values. The same PostgreSQL
password must be set for `DB_PASSWORD` and `POSTGRES_PASSWORD`.

```powershell
Copy-Item .env.example .env
```

Set a unique database password and, if you want an initial admin account, provide
`INTELLIGROCERY_ADMIN_USERNAME` and `INTELLIGROCERY_ADMIN_PASSWORD` in `.env`.
These values are intentionally blank in the example file; the app does not ship
with shared default login credentials.

### 2. Start PostgreSQL

```bash
docker compose up -d postgres
```

The database is exposed at `localhost:5432`. The Compose file starts PostgreSQL
only; start the Streamlit app separately.

### 3. Install Python dependencies

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

On macOS or Linux, activate the environment with:

```bash
source .venv/bin/activate
```

### 4. Launch IntelliGrocery

```bash
streamlit run frontend/app.py
```

Open **http://localhost:8501**. On startup, the app initializes its PostgreSQL
schema and creates synthetic transaction data when the database is empty.

---

## 🧺 Analysis pages

| Workspace | What it shows |
|:--|:--|
| Exploratory analysis | Country, product frequency, revenue, basket-size, and hourly-order views |
| Transaction encoding | Sparse basket representation and support tiers |
| Apriori mining | Candidate passes, pruning, and frequent itemsets |
| Rules analysis | Support/confidence, lift, co-occurrence, and distributions |
| Recommendations | Coverage-weighted product suggestions and cart comparisons |
| Incremental learning | Simulated purchases and rule evolution |
| Sensitivity analysis | Support/confidence parameter comparisons |
| Real-time simulation | Generated transactions and revenue updates |
| Optimization summary | Overview of the platform's basket-analysis optimizations |

### Sidebar parameters

| Parameter | Default | Effect |
|:--|:--:|:--|
| Minimum support | `0.02` | Lower values can find more itemsets and take longer |
| Minimum confidence | `0.15` | Higher values keep more confident rules |
| Minimum lift | `1.5` | Higher values focus on stronger associations |
| Maximum itemset length | `4` | Limits the number of products per itemset |

---

## 🔐 Configuration and data

- Keep `.env` local; it is ignored by Git. Never commit API keys, database
  passwords, or real account credentials.
- Default account creation is opt-in through the `INTELLIGROCERY_*` environment
  variables in `.env`. Use unique values for each installation.
- The main application data lives in PostgreSQL. Assistant conversation history is
  stored separately in `data/chat_history.sqlite3`.
- The sample database and chat-history files are runtime data and are not included
  in the repository.
- To use assistant-generated conversational responses, configure an AI provider
  key. Catalog lookup remains available without one.

---

## 🗂️ Project layout

```text
.
├── backend/
│   ├── apriori_engine.py       # Basket mining and recommendation algorithms
│   ├── data_layer.py           # PostgreSQL access and application data helpers
│   ├── db_config.py            # Environment-based database configuration
│   └── shopping_assistant.py   # Assistant catalog and conversation logic
├── frontend/
│   ├── app.py                  # Streamlit entry point and analysis pages
│   ├── pages_admin.py          # Admin workspace
│   ├── pages_user.py           # Shopper experience
│   └── shopping_assistant.py   # Chat UI
├── data/                       # Local runtime data (Git-ignored)
├── docs/                       # Setup, database, and user guides
├── tests/
└── requirements.txt
```

## 🧪 Tests

```bash
python -m unittest discover -s tests -v
```

## 📚 Guides

- [Quick start](QUICKSTART.md)
- [Admin and user guide](ADMIN_USER_GUIDE.md)
- [Database setup](DATABASE_SETUP.md)
- [Change summary](CHANGES_SUMMARY.md)

---

<div align="center">

**IntelliGrocery MBA** · From shopping baskets to actionable insights

</div>
