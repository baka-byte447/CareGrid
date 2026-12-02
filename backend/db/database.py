from dotenv import load_dotenv
from sqlalchemy.orm import declarative_base, sessionmaker

from backend.db.config import resolve_database_settings

load_dotenv()

_settings = resolve_database_settings()
DATABASE_URL = _settings.url
engine = _settings.create_engine()

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
)

Base = declarative_base()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()