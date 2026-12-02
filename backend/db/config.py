"""Database configuration shared by the application and Alembic."""

import os
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.engine import Engine, URL, make_url
from sqlalchemy.exc import ArgumentError
from sqlalchemy.pool import NullPool


class DatabaseConfigurationError(ValueError):
    """Configuration error whose message does not include credentials."""


_POSTGRES_DRIVER = "postgresql+psycopg2"
_POSTGRES_FIELDS = (
    "POSTGRES_USER", "POSTGRES_PASSWORD", "POSTGRES_HOST", "POSTGRES_PORT", "POSTGRES_DB",
)
_AUTHORITY_OPTIONS = {"host", "hostaddr", "port", "service", "user", "password", "dbname"}
_SSL_MODES = {"disable", "allow", "prefer", "require", "verify-ca", "verify-full"}


@dataclass(frozen=True)
class DatabaseSettings:
    url: URL
    supabase_session_pooler: bool = False
    supabase_transaction_pooler: bool = False

    def create_engine(self, *, for_migrations: bool = False) -> Engine:
        options = {}
        if for_migrations or self.supabase_transaction_pooler:
            # psycopg2's regular cursors do not auto-prepare statements.
            options["poolclass"] = NullPool
        if self.url.get_backend_name() == "sqlite":
            options["connect_args"] = {"check_same_thread": False}
        elif "poolclass" not in options:
            options["pool_pre_ping"] = True
            if self.supabase_session_pooler:
                # Each pooled client can occupy a server connection for its lifetime.
                options.update(pool_size=5, max_overflow=0)
        return create_engine(self.url, **options)


def resolve_database_settings(
    environ: Mapping[str, str] | None = None,
    *,
    repo_root: Path | None = None,
) -> DatabaseSettings:
    env = os.environ if environ is None else environ
    environment = env.get("APP_ENV", "development").strip().lower()
    if environment not in {"development", "test", "production"}:
        raise DatabaseConfigurationError("APP_ENV must be development, test, or production")
    production = environment == "production"

    raw_url = env.get("DATABASE_URL", "").strip()
    legacy_user = env.get("POSTGRES_USER", "").strip()
    sqlite_url = env.get("SQLITE_DATABASE_URL", "").strip()
    if raw_url:
        url = _parse_url(raw_url, "DATABASE_URL")
    elif legacy_user:
        url = _legacy_postgres_url(env, legacy_user)
    elif any(env.get(field, "").strip() for field in _POSTGRES_FIELDS):
        raise DatabaseConfigurationError("POSTGRES_USER is required with legacy PostgreSQL settings")
    elif sqlite_url:
        url = _parse_url(sqlite_url, "SQLITE_DATABASE_URL")
        if url.drivername not in {"sqlite", "sqlite+pysqlite"}:
            raise DatabaseConfigurationError("SQLITE_DATABASE_URL must use SQLite")
    elif production:
        raise DatabaseConfigurationError("Production requires DATABASE_URL or POSTGRES_USER")
    else:
        root = repo_root or Path(__file__).resolve().parents[2]
        url = URL.create("sqlite", database=str(root / "caregrid.db"))

    if url.drivername in {"sqlite", "sqlite+pysqlite"}:
        if production:
            raise DatabaseConfigurationError("Production requires PostgreSQL")
        if any(part is not None for part in (url.host, url.port, url.username, url.password)):
            raise DatabaseConfigurationError("SQLite URLs must specify a local path or in-memory database")
        return DatabaseSettings(url)
    if url.drivername not in {"postgres", "postgresql", _POSTGRES_DRIVER}:
        raise DatabaseConfigurationError("DATABASE_URL must use PostgreSQL with psycopg2 or local SQLite")
    return _postgres_settings(url.set(drivername=_POSTGRES_DRIVER), env, production)


def _parse_url(value: str, variable: str) -> URL:
    try:
        return make_url(value)
    except (ArgumentError, ValueError):
        pass
    raise DatabaseConfigurationError(f"{variable} is invalid")


def _legacy_postgres_url(env: Mapping[str, str], username: str) -> URL:
    try:
        port = int(env.get("POSTGRES_PORT", "5432"))
    except ValueError:
        raise DatabaseConfigurationError("POSTGRES_PORT must be a valid TCP port") from None
    if not 1 <= port <= 65535:
        raise DatabaseConfigurationError("POSTGRES_PORT must be a valid TCP port")
    return URL.create(
        _POSTGRES_DRIVER,
        username=username,
        password=env.get("POSTGRES_PASSWORD"),
        host=env.get("POSTGRES_HOST", "localhost").strip(),
        port=port,
        database=env.get("POSTGRES_DB", "caregrid").strip(),
    )


def _postgres_settings(
    url: URL, env: Mapping[str, str], production: bool
) -> DatabaseSettings:
    if not (url.host and url.username and url.database):
        raise DatabaseConfigurationError("PostgreSQL requires a host, username, and database name")
    if url.port is not None and not 1 <= url.port <= 65535:
        raise DatabaseConfigurationError("PostgreSQL URL must specify a valid TCP port")
    # Keep the endpoint in the authority so TLS and pool selection use the same host as libpq.
    if (_AUTHORITY_OPTIONS | {"requiressl"}) & url.query.keys():
        raise DatabaseConfigurationError("PostgreSQL URL query contains unsupported connection options")
    if any(isinstance(value, tuple) for value in url.query.values()):
        raise DatabaseConfigurationError("PostgreSQL URL query options must appear only once")

    host = url.host.lower().rstrip(".")
    if not host or any(character in "@,\\?#" or character.isspace() for character in host):
        raise DatabaseConfigurationError("PostgreSQL requires a valid single host")
    shared_pooler = host.endswith(".pooler.supabase.com")
    supabase = shared_pooler or host.endswith(".supabase.co")
    if supabase and url.port is None:
        url = url.set(port=5432)
    verify_tls = production or supabase
    if verify_tls and url.host.startswith("/"):
        raise DatabaseConfigurationError("Verified PostgreSQL TLS requires a TCP host")

    query = dict(url.query)
    for option in ("sslmode", "sslrootcert", "sslcert", "sslkey"):
        value = env.get(f"POSTGRES_{option.upper()}", "").strip()
        if value:
            query.setdefault(option, value)
    if verify_tls:
        query.setdefault("sslmode", "verify-full")
        if query["sslmode"] != "verify-full":
            raise DatabaseConfigurationError("Supabase and production PostgreSQL require sslmode=verify-full")
        # libpq otherwise prefers GSS encryption over TLS when GSS is available.
        query["gssencmode"] = "disable"
    if "sslmode" in query and query["sslmode"] not in _SSL_MODES:
        raise DatabaseConfigurationError("PostgreSQL sslmode is invalid")
    query.setdefault("connect_timeout", "10")

    return DatabaseSettings(
        url.set(query=query),
        supabase_session_pooler=shared_pooler and url.port == 5432,
        supabase_transaction_pooler=supabase and url.port == 6543,
    )
