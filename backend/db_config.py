"""Database configuration module (PostgreSQL only)."""
import os


DATABASE_URL = os.getenv("DATABASE_URL") or os.getenv("POSTGRES_URL") or os.getenv("DATABASE_URI")

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "port": int(os.getenv("DB_PORT", 5432)),
    "user": os.getenv("DB_USER", "intelligrocery"),
    "password": os.getenv("DB_PASSWORD", ""),
    "database": os.getenv("DB_NAME", "intelligrocery"),
}

DB_CONNECTION_STRING = DATABASE_URL or (
    f"postgresql://{DB_CONFIG['user']}:{DB_CONFIG['password']}@"
    f"{DB_CONFIG['host']}:{DB_CONFIG['port']}/{DB_CONFIG['database']}"
)


def get_db_connection():
    """Connect with an explicit URL or environment-provided PostgreSQL settings."""
    import psycopg2

    if DATABASE_URL:
        return psycopg2.connect(DATABASE_URL)

    if not DB_CONFIG["password"]:
        raise RuntimeError("Set DATABASE_URL or DB_PASSWORD before connecting to PostgreSQL.")

    return psycopg2.connect(
        host=DB_CONFIG["host"],
        port=DB_CONFIG["port"],
        user=DB_CONFIG["user"],
        password=DB_CONFIG["password"],
        database=DB_CONFIG["database"],
    )


def get_db_type() -> str:
    """Get current database type."""
    return "postgres"
