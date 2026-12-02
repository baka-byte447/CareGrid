"""Database configuration tests using only SQLite and synthetic PostgreSQL URLs."""

from io import StringIO
from traceback import format_exception
from unittest.mock import Mock

import psycopg2
import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import text
from sqlalchemy.pool import NullPool, QueuePool

from backend.db.config import DatabaseConfigurationError, resolve_database_settings


def test_sqlite_fallback(tmp_path):
    settings = resolve_database_settings({}, repo_root=tmp_path)
    assert settings.url.get_backend_name() == "sqlite"
    assert settings.url.database == str(tmp_path / "caregrid.db")
    engine = settings.create_engine()
    try:
        with engine.connect() as connection:
            assert connection.execute(text("SELECT 1")).scalar_one() == 1
    finally:
        engine.dispose()


@pytest.mark.parametrize("scheme", ["postgres", "postgresql", "postgresql+psycopg2"])
def test_database_url_takes_precedence_over_legacy_fields(scheme):
    settings = resolve_database_settings({
        "DATABASE_URL": f"{scheme}://app:p%40ss%2Fword@db.example:5440/caregrid",
        "POSTGRES_USER": "legacy_user",
        "POSTGRES_PORT": "invalid",
    })
    assert settings.url.drivername == "postgresql+psycopg2"
    assert settings.url.username == "app"
    assert settings.url.password == "p@ss/word"
    assert settings.url.port == 5440
    assert "p@ss/word" not in repr(settings)


def test_legacy_postgres_settings_preserve_local_defaults():
    settings = resolve_database_settings({"POSTGRES_USER": "app", "POSTGRES_PASSWORD": "p@ss/word"})
    assert settings.url.username == "app"
    assert settings.url.password == "p@ss/word"
    assert (settings.url.host, settings.url.port, settings.url.database) == (
        "localhost", 5432, "caregrid",
    )
    assert "sslmode" not in settings.url.query


@pytest.mark.parametrize(
    ("host", "port", "expected_pool", "max_overflow"),
    [
        ("db.project.supabase.co", 5432, QueuePool, 10),
        ("aws-0-region.pooler.supabase.com", 5432, QueuePool, 0),
        ("aws-0-region.pooler.supabase.com", 6543, NullPool, None),
        ("db.project.supabase.co", 6543, NullPool, None),
    ],
)
def test_supabase_pooling_and_verified_tls(host, port, expected_pool, max_overflow):
    settings = resolve_database_settings({
        "DATABASE_URL": f"postgresql://app@{host}:{port}/postgres",
        "POSTGRES_SSLROOTCERT": "/certs/supabase.crt",
    })
    engine = settings.create_engine()
    try:
        assert isinstance(engine.pool, expected_pool)
        if expected_pool is QueuePool:
            assert engine.pool._pre_ping
            assert engine.pool.size() == 5
            assert engine.pool._max_overflow == max_overflow
        _, kwargs = engine.dialect.create_connect_args(engine.url)
        assert kwargs["sslmode"] == "verify-full"
        assert kwargs["sslrootcert"] == "/certs/supabase.crt"
        assert kwargs["gssencmode"] == "disable"
        assert kwargs["connect_timeout"] == "10"
    finally:
        engine.dispose()


def test_url_tls_options_override_environment_defaults():
    settings = resolve_database_settings({
        "APP_ENV": "production",
        "DATABASE_URL": "postgresql://app@db.example/db?sslmode=verify-full&sslrootcert=%2Fcerts%2Furl.crt",
        "POSTGRES_SSLMODE": "prefer",
        "POSTGRES_SSLROOTCERT": "/certs/env.crt",
    })
    assert settings.url.query["sslmode"] == "verify-full"
    assert settings.url.query["sslrootcert"] == "/certs/url.crt"


def test_legacy_postgres_tls_options():
    settings = resolve_database_settings({
        "APP_ENV": "production",
        "POSTGRES_USER": "app",
        "POSTGRES_HOST": "db.example",
        "POSTGRES_SSLROOTCERT": "/certs/legacy.crt",
    })
    assert settings.url.query["sslmode"] == "verify-full"
    assert settings.url.query["sslrootcert"] == "/certs/legacy.crt"


@pytest.mark.parametrize(("env", "message"), [
    ({"APP_ENV": "production"}, "Production requires DATABASE_URL"),
    ({"APP_ENV": "production", "DATABASE_URL": "sqlite://"}, "Production requires PostgreSQL"),
    ({"POSTGRES_HOST": "db.example"}, "POSTGRES_USER is required"),
    ({"POSTGRES_USER": "app", "POSTGRES_PORT": "99999"}, "valid TCP port"),
    ({"DATABASE_URL": "mysql://app@db.example/caregrid"}, "must use PostgreSQL"),
    ({"DATABASE_URL": "postgresql://db.example"}, "requires a host, username, and database"),
    ({"DATABASE_URL": "postgresql://app@db.example:0/db"}, "valid TCP port"),
    ({"DATABASE_URL": "postgresql+asyncpg://app@db.example/db"}, "with psycopg2"),
    ({"DATABASE_URL": "postgresql://app@db.example/db?host=other.example"}, "unsupported connection options"),
    ({"DATABASE_URL": "postgresql://app@db.example/db?sslmode=invalid"}, "sslmode is invalid"),
])
def test_invalid_or_missing_configuration(env, message):
    with pytest.raises(DatabaseConfigurationError, match=message):
        resolve_database_settings(env)


@pytest.mark.parametrize("sslmode", ["disable", "allow", "prefer", "require", "verify-ca"])
@pytest.mark.parametrize(("host", "environment"), [
    ("db.example", "production"),
    ("db.project.supabase.co", "development"),
    ("aws-0-region.pooler.supabase.com:6543", "development"),
])
def test_verified_tls_cannot_be_downgraded(host, environment, sslmode):
    with pytest.raises(DatabaseConfigurationError, match="require sslmode=verify-full"):
        resolve_database_settings({
            "APP_ENV": environment,
            "DATABASE_URL": f"postgresql://app@{host}/db?sslmode={sslmode}",
        })


def test_malformed_url_error_omits_credentials():
    env = {"DATABASE_URL": "app:example-secret@db.example"}
    with pytest.raises(DatabaseConfigurationError, match="DATABASE_URL is invalid") as error:
        resolve_database_settings(env)
    assert "example-secret" not in "".join(format_exception(error.value))


def test_alembic_online_uses_resolved_postgres_options(monkeypatch):
    monkeypatch.setenv("APP_ENV", "production")
    monkeypatch.setenv(
        "DATABASE_URL",
        "postgresql://app:p%40ss@aws-0-region.pooler.supabase.com:5432/postgres",
    )
    monkeypatch.setenv("POSTGRES_SSLMODE", "verify-full")
    monkeypatch.setenv("POSTGRES_SSLROOTCERT", "/certs/supabase.crt")
    connect = Mock(side_effect=RuntimeError("stop before connecting"))
    monkeypatch.setattr(psycopg2, "connect", connect)

    with pytest.raises(RuntimeError, match="stop before connecting"):
        command.current(Config("alembic.ini"))

    connect.assert_called_once()
    assert connect.call_args.kwargs["password"] == "p@ss"
    assert connect.call_args.kwargs["sslmode"] == "verify-full"
    assert connect.call_args.kwargs["sslrootcert"] == "/certs/supabase.crt"


def test_alembic_offline_uses_postgres_dialect(monkeypatch):
    monkeypatch.setenv("APP_ENV", "production")
    monkeypatch.setenv("DATABASE_URL", "postgresql://app@db.project.supabase.co/postgres")
    monkeypatch.setenv("POSTGRES_SSLMODE", "verify-full")
    output = StringIO()
    command.upgrade(Config("alembic.ini", output_buffer=output), "head", sql=True)
    assert "SERIAL" in output.getvalue()
