# IntelliGrocery Quick Start

Follow the [README quick start](README.md#-quick-start) to configure PostgreSQL,
install Python dependencies, and launch the Streamlit app.

## First run

1. Copy `.env.example` to `.env`.
2. Set a unique `POSTGRES_PASSWORD` and the matching `DB_PASSWORD`.
3. Optionally set an initial admin account with
   `INTELLIGROCERY_ADMIN_USERNAME` and `INTELLIGROCERY_ADMIN_PASSWORD`.
4. Start the database with `docker compose up -d postgres`.
5. Install dependencies with `pip install -r requirements.txt`.
6. Launch with `streamlit run frontend/app.py`.

The database schema and synthetic transaction sample are initialized by the app.
There are no shared default login credentials; configure an initial account in
your private `.env` file or use the app's account registration flow.

## Troubleshooting

### PostgreSQL connection fails

- Confirm the database container is healthy: `docker compose ps`.
- Check that `DB_HOST`, `DB_PORT`, `DB_USER`, and `DB_NAME` match your database.
- Make sure `DB_PASSWORD` matches the database password.
- Alternatively, set `DATABASE_URL` and leave the individual database settings
  unused.

### Streamlit port is busy

```bash
streamlit run frontend/app.py --server.port 8502
```

### Assistant replies are unavailable

Catalog lookups do not require an AI provider. Configure a provider key in `.env`
and restart Streamlit to enable generated conversational replies.
